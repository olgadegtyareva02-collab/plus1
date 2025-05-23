from rest_framework import serializers
from .models import HealthWorkerSlot, InvestigationSlot

class HealthWorkerSlotSer(serializers.ModelSerializer):
    class Meta:
        model  = HealthWorkerSlot
        fields = "__all__"

class InvestigationSlotSer(serializers.ModelSerializer):
    class Meta:
        model  = InvestigationSlot
        fields = "__all__"
