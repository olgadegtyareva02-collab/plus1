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
    # Поле для готового диагноза. 
    # Если вы храните результат диагноза в Encounter.diagnosis, используйте CharField:
    diagnosis = serializers.CharField(read_only=True)

    # Если диагноз вычисляется методом get_diagnosis(), вместо CharField раскомментируйте:
    # diagnosis = serializers.SerializerMethodField()

    class Meta:
        model = Encounter
        fields = '__all__'
        read_only_fields = ('id', 'datetime', 'trace_id', 'diagnosis')

    # Если вы используете SerializerMethodField, раскомментируйте этот метод:
    # def get_diagnosis(self, obj):
    #     return obj.get_diagnosis()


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
