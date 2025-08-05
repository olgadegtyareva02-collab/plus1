from rest_framework import serializers
from encounters.models import Encounter
from rules.models import Rule


class EncounterSymptomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Encounter
        fields = ['id', 'symptom_triggers']


class RuleTriggerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rule
        fields = ['code', 'triggers']
