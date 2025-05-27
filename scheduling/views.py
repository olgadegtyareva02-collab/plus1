from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import MultiPartParser, FormParser

from accounts.permissions import IsScheduler, IsHealthWorkerOrAdmin
from .models import (
    InvestigationSlot,
    InvestigationBooking,
    HealthWorkerSlot,
    HealthWorkerBooking,
    InvestigationResultFile,
)
from .serializers import (
    InvestigationSlotSer,
    InvestigationBookingSer,
    HealthWorkerSlotSer,
    HealthWorkerBookingSer,
    InvestigationResultFileSer,
)
from encounters.models import Encounter


class InvestigationSlotViewSet(ModelViewSet):
    """
    CRUD для слотов исследований.
    Только пользователи с ролью SCHEDULER или Admin могут управлять слотами.
    """
    queryset = InvestigationSlot.objects.select_related(
        "investigation_type", "created_by"
    )
    serializer_class = InvestigationSlotSer
    permission_classes = [IsAuthenticated, (IsScheduler | IsAdminUser)]


class InvestigationBookingViewSet(ModelViewSet):
    """
    CRUD для записей пациентов на исследование.
    Пациенты видят только свои записи, Admin и Scheduler — все.
    """
    serializer_class = InvestigationBookingSer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = InvestigationBooking.objects.select_related(
            "slot", "encounter", "patient"
        )
        if getattr(user, 'role', None) in ("ADMIN", "SCHEDULER"):
            return qs
        return qs.filter(patient=user)


class HealthWorkerSlotViewSet(ModelViewSet):
    """
    Слоты приёма врача.
    Scheduler или Admin могут создавать слоты заранее.
    Медработник может создавать слот только во время своего открытого приёма.
    """
    queryset = HealthWorkerSlot.objects.select_related(
        "health_worker", "clinic", "created_by"
    )
    serializer_class = HealthWorkerSlotSer
    permission_classes = [IsAuthenticated, (IsScheduler | IsAdminUser | IsHealthWorkerOrAdmin)]

    def perform_create(self, serializer):
        user = self.request.user
        if user.role == "HEALTH_WORKER":
            if not Encounter.objects.filter(
                health_worker__user=user,
                status=Encounter.STATUS_OPEN
            ).exists():
                raise PermissionDenied(
                    "Вы можете создавать слот только во время своего открытого приёма."
                )
        serializer.save(created_by=user)


class HealthWorkerBookingViewSet(ModelViewSet):
    """
    Бронь пациента на приём к врачу.
    Врач может записать пациента только во время текущего визита.
    Admin может создавать любые брони.
    Пациенты не имеют доступа.
    """
    queryset = HealthWorkerBooking.objects.select_related(
        "slot", "encounter", "patient"
    )
    serializer_class = HealthWorkerBookingSer
    permission_classes = [IsAuthenticated, IsHealthWorkerOrAdmin]

    def perform_create(self, serializer):
        user = self.request.user
        if user.role == "HEALTH_WORKER":
            if not Encounter.objects.filter(
                health_worker__user=user,
                status=Encounter.STATUS_OPEN
            ).exists():
                raise PermissionDenied(
                    "У вас нет открытого приёма для записи пациента."
                )
        serializer.save()


class InvestigationResultFileViewSet(ModelViewSet):
    """
    CRUD для файлов результатов исследования.
    Пациенты видят и создают только свои файлы, Admin — любые.
    """
    queryset = InvestigationResultFile.objects.select_related(
        "booking", "uploaded_by"
    )
    serializer_class = InvestigationResultFileSer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if getattr(user, 'role', None) == "ADMIN":
            return qs
        return qs.filter(uploaded_by=user)

    def perform_create(self, serializer):
        user = self.request.user
        booking = serializer.validated_data.get("booking")
        if booking.patient != user and user.role != "ADMIN":
            raise PermissionDenied("Нельзя загружать файл за другого пациента.")
        serializer.save(uploaded_by=user)
