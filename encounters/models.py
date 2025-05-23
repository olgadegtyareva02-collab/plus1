from django.db import models
from django.conf import settings
from clinics.models import Clinic
from accounts.models import HealthWorkerProfile
from recommendations.models import Recommendation

class Encounter(models.Model):
    """
    Сама «встреча» пациента с медработником.
    """
    patient        = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        limit_choices_to={"role": "PATIENT"},
        on_delete=models.CASCADE,
        related_name="encounters"
    )
    health_worker  = models.ForeignKey(
        HealthWorkerProfile,
        on_delete=models.CASCADE,
        related_name="encounters"
    )
    clinic         = models.ForeignKey(
        Clinic,
        on_delete=models.PROTECT
    )
    datetime       = models.DateTimeField(auto_now_add=True)
    trace_id       = models.UUIDField(db_index=True, editable=False)
    notes          = models.TextField(blank=True)
    anamnesis      = models.TextField(
        blank=True,
        help_text="Свободный текст анамнеза пациента"
    )

class PrimaryExamination(models.Model):
    encounter      = models.OneToOneField(
        Encounter, on_delete=models.CASCADE, related_name="primary_exam"
    )
    blood_pressure = models.CharField(max_length=16)
    heart_rate     = models.PositiveSmallIntegerField()
    temperature    = models.DecimalField(max_digits=4, decimal_places=1)

class ComplaintsAndAssumptions(models.Model):
    encounter      = models.OneToOneField(
        Encounter, on_delete=models.CASCADE, related_name="complaints"
    )
    complaints     = models.TextField()
    assumptions    = models.TextField(blank=True)

class EncounterRecommendation(models.Model):
    """
    Рекомендации, которые доктор дал на приёме,
    основанные на rule-engine.
    """
    encounter       = models.ForeignKey(
        Encounter, on_delete=models.CASCADE, related_name="recommendations"
    )
    recommendation  = models.ForeignKey(
        Recommendation, on_delete=models.PROTECT
    )

class EncounterReferral(models.Model):
    """
    Направление на консультацию/исследование прямо с визита.
    """
    encounter     = models.ForeignKey(
        Encounter, on_delete=models.CASCADE, related_name="referrals"
    )
    referral_type = models.ForeignKey(
        "recommendations.ReferralType", on_delete=models.PROTECT
    )

class MedicalAssignment(models.Model):
    """
    Дополнительные назначения (например физиолечение),
    не вошедшие в рецепт.
    """
    encounter   = models.ForeignKey(
        Encounter, on_delete=models.CASCADE, related_name="assignments"
    )
    description = models.TextField()