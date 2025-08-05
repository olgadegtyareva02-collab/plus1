# encounters/models.py

import os
import uuid
from django.db import models
from django.conf import settings
from clinics.models import Clinic
from accounts.models import HealthWorkerProfile
from rules.utils import extract_trigger_words_from_description
from recommendations.utils import load_recommendations


class Encounter(models.Model):
    """
    Сама «встреча» пациента с медработником.
    Хранит информацию о пациенте, медработнике, клинике, времени визита,
    старые заметки, жалобы, анамнез, автоматически вычисляет
    symptom_triggers и на их основе выставляет наиболее релевантный диагноз.
    """
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        limit_choices_to={"role": "PATIENT"},
        on_delete=models.CASCADE,
        related_name="encounters",
        help_text="Пациент, участвующий во встрече"
    )
    health_worker = models.ForeignKey(
        HealthWorkerProfile,
        on_delete=models.CASCADE,
        related_name="encounters",
        help_text="Медработник, проводящий визит"
    )
    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.PROTECT,
        help_text="Клиника, где прошёл приём"
    )
    datetime = models.DateTimeField(
        auto_now_add=True,
        help_text="Дата и время создания визита"
    )

    # Оригинальный notes пока оставляем, чтобы не сломать совместимость
    notes = models.TextField(
        blank=True,
        help_text=""
    )

    # Поля, откуда берём текст для поиска «триггер-слов»
    complaints = models.TextField(
        blank=True,
        help_text="Свободный текст жалоб пациента"
    )
    anamnesis = models.TextField(
        blank=True,
        help_text="Свободный текст анамнеза пациента"
    )
    # JSONField для хранения списка «триггер-слов» (англ. + рус. леммы)
    symptom_triggers = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Триггеры симптомов",
        help_text="Список триггер-слов"
    )

    STATUS_OPEN = 'open'
    STATUS_CLOSED = 'closed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_OPEN, 'Открыт'),
        (STATUS_CLOSED, 'Завершён'),
        (STATUS_CANCELLED, 'Отменён'),
    ]
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_OPEN,
        help_text="Текущий статус приёма"
    )
    feedback = models.TextField(
        blank=True,
        help_text="Отзыв медицинского работника для разработчиков"
    )

    def save(self, *args, **kwargs):
        """
        1) Собираем symptom_triggers: из notes, complaints и anamnesis
           извлекаем слова через extract_trigger_words_from_description.
        2) Сохраняем Encounter, чтобы в self.id уже был актуальный PK.
        3) После сохранения:
           a) Записываем объединённый файл с жалобами и анамнезом в data/encounter_<id>.txt
           b) Пытаемся проставить наиболее релевантный диагноз по триггерам.
        """
        # 1) Собираем set триггер-слов
        triggers = set()
        if self.notes:
            triggers.update(extract_trigger_words_from_description(self.notes))
        if self.complaints:
            triggers.update(extract_trigger_words_from_description(self.complaints))
        if self.anamnesis:
            triggers.update(extract_trigger_words_from_description(self.anamnesis))

        # Записываем список триггер-слов (sorted для удобства)
        self.symptom_triggers = sorted(triggers)

        # 2) Сохраняем объект, чтобы у него появился self.id
        super().save(*args, **kwargs)

        # 3a) Записываем объединённый файл: "Жалобы" + "Анамнез"
        combined_text = ""
        if self.complaints:
            combined_text += "Жалобы:\n" + self.complaints.strip() + "\n\n"
        if self.anamnesis:
            combined_text += "Анамнез:\n" + self.anamnesis.strip() + "\n"

        # Путь до папки data (BASE_DIR/data)
        data_dir = os.path.join(settings.BASE_DIR, "data")
        os.makedirs(data_dir, exist_ok=True)

        # Полное имя файла: data/encounter_<id>.txt
        file_path = os.path.join(data_dir, f"encounter_{self.id}.txt")
        # Записываем файл в UTF-8
        with open(file_path, "w", encoding="utf-8") as fout:
            fout.write(combined_text)

        # 3b) Автоматическая постановка наиболее релевантного диагноза
        self._auto_populate_diagnoses()

    def _auto_populate_diagnoses(self):
        """
        Находим диагнозиc, у которых пересечение триггер-слов с self.symptom_triggers
        максимально. Если пересечение есть, создаём только один диагноз с наивысшей релевантностью.
        """
        from .models import EncounterDiagnosis

        # load_recommendations() возвращает dict вида { "I10": {...}, "J45": {...}, ... }
        diagnoses_dict = load_recommendations()

        patient_triggers = set(self.symptom_triggers)

        # Список кортежей (код, число совпадений)
        scored = []
        for code, info in diagnoses_dict.items():
            diag_triggers = set(info.get("triggers", []))
            overlap_count = len(patient_triggers.intersection(diag_triggers))
            if overlap_count > 0:
                scored.append((code, overlap_count))

        # Если нет совпадений - ничего не создаём
        if not scored:
            return

        # Сортируем по убыванию числа совпадений
        scored.sort(key=lambda x: x[1], reverse=True)

        # Для каждого кода создаём EncounterDiagnosis (если ещё нет)
        from .models import EncounterDiagnosis
        for code, match_count in scored:
            EncounterDiagnosis.objects.get_or_create(
                encounter=self,
                code=code,
                defaults={'confirmed': False}
            )
            
    def close(self):
        """Помечает приём как завершённый и сохраняет изменение."""
        self.status = self.STATUS_CLOSED
        self.save()

    def __str__(self):
        return f"Encounter {self.id} ({self.patient}) at {self.datetime.isoformat()}"


class PrimaryExamination(models.Model):
    """
    Результаты первичного осмотра пациента: температура, давление, ЧСС, общее состояние, кожные покровы, суставы,
    позвоночник, органы дыхания, сердце, живот, печень, мочеиспускание, почки, стул.
    """
    encounter = models.OneToOneField(
        Encounter,
        on_delete=models.CASCADE,
        related_name="primary_exam",
        help_text="Связь с визитом"
    )
    temperature = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        help_text="Температура тела (°C)"
    )
    blood_pressure = models.CharField(
        max_length=7,
        help_text="Артериальное давление, например '120/80'"
    )
    heart_rate = models.PositiveSmallIntegerField(
        help_text="Частота сердечных сокращений (уд/мин)"
    )
    general_condition = models.TextField(
        blank=True,
        help_text="Общее состояние"
    )
    skin = models.TextField(
        blank=True,
        help_text="Кожные покровы"
    )
    joints = models.TextField(
        blank=True,
        help_text="Суставы"
    )
    spine = models.TextField(
        blank=True,
        help_text="Позвоночник"
    )
    respiratory_system = models.TextField(
        blank=True,
        help_text="Органы дыхания"
    )
    heart = models.TextField(
        blank=True,
        help_text="Сердце"
    )
    abdomen = models.TextField(
        blank=True,
        help_text="Живот"
    )
    liver = models.TextField(
        blank=True,
        help_text="Печень"
    )
    urination = models.TextField(
        blank=True,
        help_text="Мочеиспускание"
    )
    kidneys = models.TextField(
        blank=True,
        help_text="Почки"
    )
    stool = models.TextField(
        blank=True,
        help_text="Стул"
    )

    def __str__(self):
        return f"Primary exam for Encounter {self.encounter.id}"


class EncounterDiagnosis(models.Model):
    """
    Диагноз, выставленный при визите.
    Поля:
      - code (код диагноза из recommendations.json)
      - desc (описание, подтягивается автоматически по коду)
      - confirmed (поставил ли врач галочку «Подтверждён»)
    """
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="diagnoses",
        help_text="Связь с приемом"
    )
    code = models.CharField(
        max_length=16,
        help_text="Код диагноза из recommendations.json"
    )
    desc = models.CharField(
        max_length=256,
        help_text="Описание диагноза из recommendations.json"
    )
    confirmed = models.BooleanField(
        default=False,
        help_text="Подтверждён ли диагноз медицинским работником"
    )

    class Meta:
        unique_together = ("encounter", "code")

    def save(self, *args, **kwargs):
        """
        Когда мы создаём EncounterDiagnosis(code= ...), подгружаем из JSON
        self.desc по ключу self.code; если там нет — оставляем desc пустым.
        """
        data = load_recommendations()
        diagnoses_dict = data  # load_recommendations() возвращает dict напрямую

        if self.code in diagnoses_dict:
            self.desc = diagnoses_dict[self.code].get("desc", "")
        else:
            # Если вдруг такого кода нет в JSON-е
            self.desc = self.desc or ""

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Diagnosis {self.code} for Encounter {self.encounter.id}"


class EncounterInstrumental(models.Model):
    """Инструментальные исследования, выбранные при визите."""
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="instr_studies",
        help_text="Связь с приемом"
    )
    code = models.CharField(
        max_length=32,
        help_text="Код исследования из recommendations.json"
    )
    label = models.CharField(
        max_length=128,
        help_text="Наименование исследования"
    )
    rubric_url = models.URLField(
        blank=True,
        help_text="Ссылка на рубрикатор"
    )

    def save(self, *args, **kwargs):
        data = load_recommendations()
        instr_dict = data.get("instrumental", {})

        if self.code in instr_dict:
            info = instr_dict[self.code]
            self.label = info.get("label", "")
            self.rubric_url = info.get("rubric_url", "")
        else:
            self.label = self.label or ""
            self.rubric_url = self.rubric_url or ""

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Instrumental {self.code} for Encounter {self.encounter.id}"


class EncounterSpecialistReferral(models.Model):
    """Направление на консультацию со специалистом."""
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="spec_referrals",
        help_text="Связь с приемом"
    )
    code = models.CharField(
        max_length=32,
        help_text="Код специалиста из recommendations.json"
    )
    label = models.CharField(
        max_length=128,
        help_text="Название консультации"
    )
    rubric_url = models.URLField(
        blank=True,
        help_text="Ссылка на рубрикатор"
    )

    def save(self, *args, **kwargs):
        data = load_recommendations()
        spec_dict = data.get("specialists", {})

        if self.code in spec_dict:
            info = spec_dict[self.code]
            self.label = info.get("label", "")
            self.rubric_url = info.get("rubric_url", "")
        else:
            self.label = self.label or ""
            self.rubric_url = self.rubric_url or ""

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Specialist {self.code} for Encounter {self.encounter.id}"


class EncounterTreatment(models.Model):
    """Рекомендация по лечению вместе с комментарием медицинского работника."""
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="treatments",
        help_text="Связь с приемом"
    )
    code = models.CharField(
        max_length=32,
        help_text="Код лечения из recommendations.json"
    )
    label = models.CharField(
        max_length=128,
        help_text="Название лечения"
    )
    comment = models.TextField(
        blank=True,
        help_text="Комментарий врача"
    )
    rubric_url = models.URLField(
        blank=True,
        help_text="Ссылка на рубрикатор"
    )

    def save(self, *args, **kwargs):
        data = load_recommendations()
        treat_dict = data.get("treatments", {})

        if self.code in treat_dict:
            info = treat_dict[self.code]
            self.label = info.get("label", "")
            self.rubric_url = info.get("rubric_url", "")
        else:
            self.label = self.label or ""
            self.rubric_url = self.rubric_url or ""

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Treatment {self.code} for Encounter {self.encounter.id}"


class MedicalAssignment(models.Model):
    """
    Дополнительная информация о приёме или назначениях (комментарии медицинского работника).
    """
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="assignments",
        help_text="Связь с приеммом"
    )
    description = models.TextField(
        help_text="Комментарий медицинского работника"
    )

    def __str__(self):
        return f"Assignment for Encounter {self.encounter.id}"
