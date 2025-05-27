from django.db import models
from django.conf import settings
from clinics.models import Clinic
from accounts.models import HealthWorkerProfile


class Encounter(models.Model):
    """
    Сама «встреча» пациента с медработником.
    Хранит информацию о пациенте, медработнике, клинике, времени визита,
    жалобах, анамнезе, статусе приёма и отзыв врача.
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
    trace_id = models.UUIDField(
        db_index=True,
        editable=False,
        help_text="Уникальный идентификатор встречи"
    )
    complaints = models.TextField(
        blank=True,
        help_text="Свободный текст жалоб пациента"
    )
    anamnesis = models.TextField(
        blank=True,
        help_text="Свободный текст анамнеза пациента"
    )
    # Статус приёма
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
        help_text="Отзыв врача для администраторов"
    )

    def close(self):
        """Помечает приём как завершённый и сохраняет изменение."""
        self.status = self.STATUS_CLOSED
        self.save()

    def __str__(self):
        return f"Encounter {self.id} ({self.patient}) at {self.datetime.isoformat()}"


class PrimaryExamination(models.Model):
    """
    Результаты первичного осмотра пациента:
    температура, давление, ЧСС, общее состояние, кожные покровы, суставы,
    позвоночник, органы дыхания, сердце, живот, печень, мочеиспускание,
    почки, стул.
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
    Хранит код, описание диагноза и флаг подтверждения.
    """
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="diagnoses",
        help_text="Связь с визитом"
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
        help_text="Подтверждён ли диагноз врачом"
    )

    class Meta:
        unique_together = ("encounter", "code")

    def __str__(self):
        return f"Diagnosis {self.code} for Encounter {self.encounter.id}"


class EncounterInstrumental(models.Model):
    """Инструментальные исследования, выбранные при визите."""
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="instr_studies",
        help_text="Связь с визитом"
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

    def __str__(self):
        return f"Instrumental {self.code} for Encounter {self.encounter.id}"


class EncounterSpecialistReferral(models.Model):
    """Направление на консультацию со специалистом."""
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="spec_referrals",
        help_text="Связь с визитом"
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

    def __str__(self):
        return f"Specialist {self.code} for Encounter {self.encounter.id}"


class EncounterTreatment(models.Model):
    """Рекомендация по лечению вместе с комментарием врача."""
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="treatments",
        help_text="Связь с визитом"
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

    def __str__(self):
        return f"Treatment {self.code} for Encounter {self.encounter.id}"


class MedicalAssignment(models.Model):
    """
    Дополнительная информация о приёме или назначениях.
    """
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="assignments",
        help_text="Связь с визитом"
    )
    description = models.TextField(
        help_text="Комментарий медицинского работника"
    )

    def __str__(self):
        return f"Assignment for Encounter {self.encounter.id}"
