from django.contrib import admin
from .models import ICDCode, InvestigationType, ReferralType, TreatmentType, Recommendation

@admin.register(ICDCode)
class ICDCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "description")
    search_fields = ("code", "description")

@admin.register(InvestigationType)
class InvestigationTypeAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)

@admin.register(ReferralType)
class ReferralTypeAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)

@admin.register(TreatmentType)
class TreatmentTypeAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)

@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ("icd_code",)
    search_fields = ("icd_code__code",)
    filter_horizontal = ("investigations", "referrals", "treatments")