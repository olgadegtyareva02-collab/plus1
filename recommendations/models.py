from django.db import models

class ICDCode(models.Model):
    # Справочник МКБ-10
    code        = models.CharField(max_length=8, unique=True)  # например 'I10'
    description = models.CharField(max_length=256)              # Гипертоническая болезнь

    def __str__(self):
        return f"{self.code} — {self.description}"

class InvestigationType(models.Model):
    # Тип исследования (УЗИ, ЭКГ, анализ крови...)
    name        = models.CharField(max_length=128, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class ReferralType(models.Model):
    # Тип консультации (невролог, кардиолог...)
    name        = models.CharField(max_length=128, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class TreatmentType(models.Model):
    # Схема лечения (гипотензивная терапия, физиотерапия...)
    name        = models.CharField(max_length=128, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Recommendation(models.Model):
    # Рекомендации по одному диагнозу
    icd_code           = models.ForeignKey(
        ICDCode, on_delete=models.CASCADE, related_name="recommendations"
    )
    investigations     = models.ManyToManyField(
        InvestigationType, blank=True, related_name="recommendations"
    )
    referrals           = models.ManyToManyField(
        ReferralType, blank=True, related_name="recommendations"
    )
    treatments          = models.ManyToManyField(
        TreatmentType, blank=True, related_name="recommendations"
    )

    class Meta:
        unique_together = ("icd_code",)  # по одному диагнозу одна запись

    def __str__(self):
        return f"Recommendations for {self.icd_code.code}"
