from django.contrib import admin
from .models import (
    Encounter,
    PrimaryExamination,
    EncounterDiagnosis,
    EncounterInstrumental,
    EncounterSpecialistReferral,
    EncounterTreatment,
    MedicalAssignment,
)

@admin.register(Encounter)
class EncounterAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "health_worker", "clinic", "status", "datetime")
    list_filter = ("clinic", "status", "datetime")
    search_fields = ("patient__email", "health_worker__user__email", "trace_id")

@admin.register(PrimaryExamination)
class PrimaryExaminationAdmin(admin.ModelAdmin):
    list_display = ("encounter", "temperature", "blood_pressure", "heart_rate")
    search_fields = ("encounter__id",)

@admin.register(EncounterDiagnosis)
class EncounterDiagnosisAdmin(admin.ModelAdmin):
    list_display = ("encounter", "code", "desc", "confirmed")
    list_filter = ("confirmed",)
    search_fields = ("code", "desc")

@admin.register(EncounterInstrumental)
class EncounterInstrumentalAdmin(admin.ModelAdmin):
    list_display = ("encounter", "code", "label")
    search_fields = ("code", "label")

@admin.register(EncounterSpecialistReferral)
class EncounterSpecialistReferralAdmin(admin.ModelAdmin):
    list_display = ("encounter", "code", "label")
    search_fields = ("code", "label")

@admin.register(EncounterTreatment)
class EncounterTreatmentAdmin(admin.ModelAdmin):
    list_display = ("encounter", "code", "label")
    search_fields = ("code", "label")

@admin.register(MedicalAssignment)
class MedicalAssignmentAdmin(admin.ModelAdmin):
    list_display = ("encounter",)
    search_fields = ("encounter__id",)