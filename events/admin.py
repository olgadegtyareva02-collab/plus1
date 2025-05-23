from django.contrib import admin
from .models import Event

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display   = ("trace_id", "event_type", "occurred_at", "actor")
    list_filter    = ("event_type", "occurred_at")
    search_fields  = ("trace_id", "payload", "context")
