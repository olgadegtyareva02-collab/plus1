from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import (
    InvestigationSlot,
    InvestigationBooking,
    HealthWorkerSlot,
    HealthWorkerBooking,
    InvestigationResultFile,
)
from encounters.models import Encounter


class InvestigationSlotSer(serializers.ModelSerializer):
    class Meta:
        model = InvestigationSlot
        fields = "__all__"
        read_only_fields = ("created_by",)

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)


class InvestigationBookingSer(serializers.ModelSerializer):
    class Meta:
        model = InvestigationBooking
        fields = ("id", "slot", "encounter", "booked_at")
        read_only_fields = ("id", "booked_at")

    def validate(self, data):
        user = self.context["request"].user
        encounter = data.get("encounter")
        slot = data.get("slot")

        # Проверяем, что визит принадлежит пациенту
        if encounter.patient != user:
            raise ValidationError("Этот визит не относится к вам.")

        # Проверяем направление на исследование в данном визите
        # Используем коды исследований, назначенных в разделе 'instr_studies'
        allowed_codes = encounter.instr_studies.values_list("code", flat=True)
        if slot.investigation_type.code not in allowed_codes:
            raise ValidationError("У вас нет направления на это исследование.")

        return data

    def create(self, validated_data):
        validated_data["patient"] = self.context["request"].user
        return super().create(validated_data)


class HealthWorkerSlotSer(serializers.ModelSerializer):
    class Meta:
        model = HealthWorkerSlot
        fields = "__all__"
        read_only_fields = ("created_by",)

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)


class HealthWorkerBookingSer(serializers.ModelSerializer):
    class Meta:
        model = HealthWorkerBooking
        fields = ("id", "slot", "booked_at")
        read_only_fields = ("id", "booked_at")

    def create(self, validated_data):
        user = self.context["request"].user
        try:
            encounter = Encounter.objects.get(
                health_worker__user=user,
                status=Encounter.STATUS_OPEN
            )
        except Encounter.DoesNotExist:
            raise ValidationError("У вас нет открытого приёма.")
        validated_data["encounter"] = encounter
        validated_data["patient"] = encounter.patient
        return super().create(validated_data)
    
class InvestigationResultFileSer(serializers.ModelSerializer):
    """
    Сериализатор для загрузки/просмотра файлов результатов исследования.
    """
    class Meta:
        model = InvestigationResultFile
        fields = "__all__"
