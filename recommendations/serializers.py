from rest_framework import serializers
from .models import (
    ICDCode,
    InvestigationType,
    ReferralType,
    TreatmentType,
    Recommendation
)

class ICDCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ICDCode
        fields = ["code", "description"]

class InvestigationTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvestigationType
        fields = ["name", "description"]

class ReferralTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReferralType
        fields = ["name", "description"]

class TreatmentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TreatmentType
        fields = ["name", "description"]

class RecommendationSerializer(serializers.ModelSerializer):
    icd_code       = ICDCodeSerializer(read_only=True)
    investigations = InvestigationTypeSerializer(many=True, read_only=True)
    referrals      = ReferralTypeSerializer(many=True, read_only=True)
    treatments     = TreatmentTypeSerializer(many=True, read_only=True)

    class Meta:
        model  = Recommendation
        fields = [
            "icd_code",
            "investigations",
            "referrals",
            "treatments",
        ]
