from django.contrib import admin
from .models import HealthWorkerSlot, InvestigationSlot

@admin.register(HealthWorkerSlot)
class HealthWorkerSlotAdmin(admin.ModelAdmin):
    list_display = ("health_worker", "clinic", "start_time", "end_time")
    list_filter = ("clinic",)
    search_fields = ("health_worker__user__email",)

@admin.register(InvestigationSlot)
class InvestigationSlotAdmin(admin.ModelAdmin):
    list_display = ("investigation_type", "clinic", "start_time", "end_time")
    list_filter = ("clinic",)