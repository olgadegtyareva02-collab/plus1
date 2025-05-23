from django.shortcuts import render

from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from .models import Encounter
from .serializers import EncounterSer
from accounts.permissions import IsHealthWorkerOrAdmin

class EncounterViewSet(ModelViewSet):
    queryset = Encounter.objects.select_related(
        "patient", "health_worker", "clinic"
    )
    serializer_class = EncounterSer
    permission_classes = [IsAuthenticated, IsHealthWorkerOrAdmin]