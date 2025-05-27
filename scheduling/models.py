from django.db import models
from django.conf import settings

from encounters.models import Encounter
from clinics.models import Clinic
from accounts.models import HealthWorkerProfile


class InvestigationType(models.Model):
    """
    Тип инструментального исследования.
    Данные загружаются из recommendations.json при помощи management-команды.
    """
    code = models.CharField(
        max_length=32,
        unique=True,
        help_text="Код исследования из recommendations.json"
    )
    label = models.CharField(
        max_length=128,
        help_text="Человекочитаемое название исследования"
    )
    rubricator_url = models.URLField(
        blank=True,
        help_text="Ссылка на рубрикатор для данного исследования"
    )

    def __str__(self):
        return f"{self.code} — {self.label}"


class InvestigationSlot(models.Model):
    """
    Слот для проведения конкретного исследования.
    Пользователь с ролью 'SCHEDULER' или 'ADMIN' создаёт слоты.
    """
    investigation_type = models.ForeignKey(
        InvestigationType,
        on_delete=models.CASCADE,
        related_name="slots",
        help_text="Тип исследования, к которому относится этот слот"
    )
    start_time = models.DateTimeField(
        help_text="Время начала исследования"
    )
    end_time = models.DateTimeField(
        help_text="Время окончания исследования"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        limit_choices_to={"role__in": ["SCHEDULER", "ADMIN"]},
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_investigation_slots",
        help_text="Пользователь, создавший слот"
    )

    class Meta:
        ordering = ["start_time"]

    def __str__(self):
        return f"{self.investigation_type.code} slot {self.start_time.isoformat()}"


class InvestigationBooking(models.Model):
    """
    Запись пациента на конкретный слот исследования.
    Связь с визитом (Encounter), чтобы было понятно, на каком приёме пациент записался.
    """
    slot = models.ForeignKey(
        InvestigationSlot,
        on_delete=models.CASCADE,
        related_name="bookings",
        help_text="Слот, на который записывается пациент"
    )
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="investigation_bookings",
        help_text="Визит, в рамках которого назначено исследование"
    )
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        limit_choices_to={"role": "PATIENT"},
        on_delete=models.CASCADE,
        related_name="investigation_bookings",
        help_text="Пациент, записанный на исследование"
    )
    booked_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Дата и время создания записи"
    )

    class Meta:
        unique_together = ('slot', 'patient')

    def __str__(self):
        return f"Booking: {self.patient} -> {self.slot}"


class HealthWorkerSlot(models.Model):
    """
    Слот приёма медработника.
    Scheduler или Admin создаёт эти слоты заранее.
    Медработник может создавать слот только во время своего открытого приёма.
    """
    health_worker = models.ForeignKey(
        HealthWorkerProfile,
        on_delete=models.CASCADE,
        related_name="available_slots",
        help_text="Медработник, для которого создаётся слот"
    )
    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.CASCADE,
        help_text="Клиника проведения приёма"
    )
    start_time = models.DateTimeField(
        help_text="Время начала приёма"
    )
    end_time = models.DateTimeField(
        help_text="Время окончания приёма"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        limit_choices_to={"role__in": ["SCHEDULER", "ADMIN"]},
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_hw_slots",
        help_text="Пользователь (Scheduler/Admin), создавший слот"
    )

    class Meta:
        ordering = ["start_time"]

    def __str__(self):
        return f"HWSlot: {self.health_worker} at {self.start_time.isoformat()}"


class HealthWorkerBooking(models.Model):
    """
    Запись пациента на слот медработника.
    Медработник в рамках своего открытого визита или Admin может записать пациента.
    """
    slot = models.ForeignKey(
        HealthWorkerSlot,
        on_delete=models.CASCADE,
        related_name="bookings",
        help_text="Слот, на который записывается пациент"
    )
    encounter = models.ForeignKey(
        Encounter,
        on_delete=models.CASCADE,
        related_name="hw_bookings",
        help_text="Визит, из которого создаётся бронь"
    )
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        limit_choices_to={"role": "PATIENT"},
        on_delete=models.CASCADE,
        related_name="hw_bookings",
        help_text="Пациент, записанный на приём"
    )
    booked_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Дата и время создания брони"
    )

    class Meta:
        unique_together = ('slot', 'patient')

    def __str__(self):
        return f"HWBooking: {self.patient} -> {self.slot}"


class InvestigationResultFile(models.Model):
    """
    Файлы-результаты по записи пациента на инструментальное исследование.
    """
    booking = models.ForeignKey(
        InvestigationBooking,
        on_delete=models.CASCADE,
        related_name="result_files",
        help_text="Запись на исследование, к которой прикреплён файл"
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="investigation_files",
        help_text="Кто загрузил файл (пациент или админ)"
    )
    file = models.FileField(
        upload_to="investigation_results/%Y/%m/%d/",
        help_text="Файл с результатами исследования"
    )
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Дата и время загрузки файла"
    )

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"ResultFile {self.id} for booking {self.booking.id}"