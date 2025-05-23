from django.db import models
from django.conf import settings
from clinics.models import Clinic
from accounts.models import HealthWorkerProfile
from recommendations.models import InvestigationType

class HealthWorkerSlot(models.Model):
    """
    Слот приёма медработника в конкретной клинике.
    """
    health_worker = models.ForeignKey(
        HealthWorkerProfile,
        on_delete=models.CASCADE,
        related_name="slots"
    )
    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.PROTECT,
        related_name="healthworker_slots",
        null=True,
        blank=True,
    )
    start_time = models.DateTimeField()
    end_time   = models.DateTimeField()

    def __str__(self):
        return f"{self.health_worker.user.email} @ {self.clinic.name} ({self.start_time}–{self.end_time})"


class InvestigationSlot(models.Model):
    """
    Слот для проведения исследования (узи, анализ и т. п.) в клинике.
    """
    investigation_type = models.ForeignKey(
        InvestigationType,
        on_delete=models.PROTECT,
        related_name="slots",
        null=True,
        blank=True,
    )
    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.PROTECT,
        related_name="investigation_slots",
        null=True,
        blank=True,
    )
    start_time = models.DateTimeField()
    end_time   = models.DateTimeField()

    def __str__(self):
        return f"{self.investigation_type.name} @ {self.clinic.name} ({self.start_time}–{self.end_time})"