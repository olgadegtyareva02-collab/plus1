# encounters/admin.py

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


class EncounterDiagnosisInline(admin.TabularInline):
    model = EncounterDiagnosis
    extra = 0
    readonly_fields = ("code", "desc", "confirmed")
    can_delete = False


@admin.register(Encounter)
class EncounterAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "health_worker", "clinic", "datetime", "status")
    list_filter = ("status", "clinic")
    search_fields = ("patient__username", "health_worker__user__username")
    readonly_fields = ("symptom_triggers",)
    inlines = [EncounterDiagnosisInline]


@admin.register(PrimaryExamination)
class PrimaryExaminationAdmin(admin.ModelAdmin):
    list_display = ("encounter", "temperature", "blood_pressure", "heart_rate")


@admin.register(EncounterDiagnosis)
class EncounterDiagnosisAdmin(admin.ModelAdmin):
    list_display = ("encounter", "code", "desc", "confirmed")
    list_filter = ("confirmed",)


@admin.register(EncounterInstrumental)
class EncounterInstrumentalAdmin(admin.ModelAdmin):
    list_display = ("encounter", "code", "label")


@admin.register(EncounterSpecialistReferral)
class EncounterSpecialistReferralAdmin(admin.ModelAdmin):
    list_display = ("encounter", "code", "label")


@admin.register(EncounterTreatment)
class EncounterTreatmentAdmin(admin.ModelAdmin):
    list_display = ("encounter", "code", "label", "comment")


@admin.register(MedicalAssignment)
class MedicalAssignmentAdmin(admin.ModelAdmin):
    list_display = ("encounter", "description")
