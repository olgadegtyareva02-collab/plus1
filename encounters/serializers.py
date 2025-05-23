from rest_framework import serializers
from .models import (
    Encounter, PrimaryExamination, ComplaintsAndAssumptions,
    EncounterRecommendation, EncounterReferral, MedicalAssignment
)

class PrimaryExamSer(serializers.ModelSerializer):
    class Meta:
        model = PrimaryExamination
        exclude = ("encounter",)

class ComplaintsSer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintsAndAssumptions
        exclude = ("encounter",)

class EncounterRecommendationSer(serializers.ModelSerializer):
    class Meta:
        model = EncounterRecommendation
        fields = ["recommendation"]

class EncounterReferralSer(serializers.ModelSerializer):
    class Meta:
        model = EncounterReferral
        fields = ["referral_type"]

class MedicalAssignmentSer(serializers.ModelSerializer):
    class Meta:
        model = MedicalAssignment
        fields = ["description"]

class EncounterSer(serializers.ModelSerializer):
    primary_exam    = PrimaryExamSer()
    complaints      = ComplaintsSer()
    recommendations = EncounterRecommendationSer(many=True, read_only=True)
    referrals       = EncounterReferralSer(many=True, read_only=True)
    assignments     = MedicalAssignmentSer(many=True, read_only=True)

    class Meta:
        model  = Encounter
        fields = [
            "id", "patient", "health_worker", "clinic", "datetime", "notes", "anamnesis",
            "primary_exam", "complaints",
            "recommendations", "referrals", "assignments"
        ]

    def create(self, validated_data):
        pe_data    = validated_data.pop("primary_exam")
        comp_data  = validated_data.pop("complaints")
        encounter  = Encounter.objects.create(**validated_data)
        PrimaryExamination.objects.create(encounter=encounter, **pe_data)
        ComplaintsAndAssumptions.objects.create(encounter=encounter, **comp_data)
        from rules.engine import RuleEngine
        rec = RuleEngine.apply(encounter.patient, encounter)
        if rec:
            EncounterRecommendation.objects.create(encounter=encounter, recommendation=rec)
        return encounter