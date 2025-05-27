from django.contrib import admin
from .models import InvestigationType, InvestigationSlot, InvestigationBooking


@admin.register(InvestigationType)
class InvestigationTypeAdmin(admin.ModelAdmin):
    list_display = ("code", "label", "rubricator_url")
    search_fields = ("code", "label")


@admin.register(InvestigationSlot)
class InvestigationSlotAdmin(admin.ModelAdmin):
    list_display = ("investigation_type", "start_time", "end_time", "created_by")
    list_filter = ("investigation_type",)
    search_fields = ("investigation_type__code", "created_by__email")


@admin.register(InvestigationBooking)
class InvestigationBookingAdmin(admin.ModelAdmin):
    list_display = ("slot", "encounter", "patient", "booked_at")
    list_filter = ("slot__investigation_type", "booked_at")
    search_fields = ("patient__email", "encounter__id")