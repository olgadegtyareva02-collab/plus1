from rest_framework import serializers
from .models import (
    Encounter,
    PrimaryExamination,
    EncounterDiagnosis,
    EncounterInstrumental,
    EncounterSpecialistReferral,
    EncounterTreatment,
    MedicalAssignment,
)


class EncounterSer(serializers.ModelSerializer):
    """
    Сериализатор для модели Encounter.
    """
    class Meta:
        model = Encounter
        fields = '__all__'
        read_only_fields = ('id', 'datetime', 'trace_id')


class PrimaryExaminationSer(serializers.ModelSerializer):
    class Meta:
        model = PrimaryExamination
        fields = '__all__'


class EncounterDiagnosisSer(serializers.ModelSerializer):
    class Meta:
        model = EncounterDiagnosis
        fields = ('id', 'code', 'desc', 'confirmed')


class EncounterInstrumentalSer(serializers.ModelSerializer):
    class Meta:
        model = EncounterInstrumental
        fields = ('id', 'code', 'label', 'rubric_url')


class EncounterSpecialistReferralSer(serializers.ModelSerializer):
    class Meta:
        model = EncounterSpecialistReferral
        fields = ('id', 'code', 'label', 'rubric_url')


class EncounterTreatmentSer(serializers.ModelSerializer):
    class Meta:
        model = EncounterTreatment
        fields = ('id', 'code', 'label', 'comment', 'rubric_url')


class MedicalAssignmentSer(serializers.ModelSerializer):
    class Meta:
        model = MedicalAssignment
        fields = '__all__'
