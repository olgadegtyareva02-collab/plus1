from rest_framework import serializers
from .models import OneTimeCode, PatientProfile, User
from clinics.models import Clinic

class OTPRequestSer(serializers.Serializer):
    email   = serializers.EmailField()
    purpose = serializers.ChoiceField(choices=OneTimeCode.PURPOSES)

class OTPVerifySer(serializers.Serializer):
    email   = serializers.EmailField()
    purpose = serializers.ChoiceField(choices=OneTimeCode.PURPOSES)
    code    = serializers.RegexField(r"^\d{6}$")

class PatientProfileSerializer(serializers.ModelSerializer):
    clinics = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Clinic.objects.all(),
        help_text="Список ID клиник, к которым прикреплён пациент"
    )

    class Meta:
        model  = PatientProfile
        fields = ["address", "clinics", "insurance_policy"]

class UserSerializer(serializers.ModelSerializer):
    patient_profile = PatientProfileSerializer()

    class Meta:
        model  = User
        fields = ["id", "email", "phone", "role", "patient_profile"]
        read_only_fields = ["id", "email", "role"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("patient_profile", {})
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()

        profile = instance.patient_profile
        if profile_data:
            clinics = profile_data.pop("clinics", None)
            for attr, val in profile_data.items():
                setattr(profile, attr, val)
            profile.save()
            if clinics is not None:
                profile.clinics.set(clinics)

        return instance
