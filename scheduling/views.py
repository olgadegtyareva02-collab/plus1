from django.shortcuts import render

from rest_framework.viewsets import ModelViewSet
from accounts.permissions import IsScheduler
from .models import HealthWorkerSlot, InvestigationSlot
from .serializers import HealthWorkerSlotSer, InvestigationSlotSer

class HWSlotViewSet(ModelViewSet):
    queryset = HealthWorkerSlot.objects.all()
    serializer_class   = HealthWorkerSlotSer
    permission_classes = [IsScheduler]

class InvSlotViewSet(ModelViewSet):
    queryset = InvestigationSlot.objects.all()
    serializer_class   = InvestigationSlotSer
    permission_classes = [IsScheduler]

