from django.contrib import admin
from .models import Encounter, PrimaryExamination, ComplaintsAndAssumptions, EncounterRecommendation, EncounterReferral, MedicalAssignment

@admin.register(Encounter)
class EncounterAdmin(admin.ModelAdmin):
    list_display = ("patient", "health_worker", "clinic", "datetime")
    list_filter = ("clinic",)
    search_fields = ("patient__email",)

@admin.register(PrimaryExamination)
class PrimaryExaminationAdmin(admin.ModelAdmin):
    list_display = ("encounter", "blood_pressure", "heart_rate", "temperature")

@admin.register(ComplaintsAndAssumptions)
class ComplaintsAndAssumptionsAdmin(admin.ModelAdmin):
    list_display = ("encounter",)

@admin.register(EncounterRecommendation)
class EncounterRecommendationAdmin(admin.ModelAdmin):
    list_display = ("encounter", "recommendation")

@admin.register(EncounterReferral)
class EncounterReferralAdmin(admin.ModelAdmin):
    list_display = ("encounter", "referral_type")

@admin.register(MedicalAssignment)
class MedicalAssignmentAdmin(admin.ModelAdmin):
    list_display = ("encounter", "description")