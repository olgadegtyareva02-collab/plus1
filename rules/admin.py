from django.contrib import admin
from .models import Rule

@admin.register(Rule)
class RuleAdmin(admin.ModelAdmin):
    list_display   = ("code", "name", "version", "active")
    list_filter    = ("active", "version")
    search_fields  = ("code", "name")
    readonly_fields = ("created_at", "updated_at")
