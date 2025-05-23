from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import (
    Recommendation,
    ICDCode,
    InvestigationType,
    ReferralType,
    TreatmentType,
)
from .serializers import (
    RecommendationSerializer,
    ICDCodeSerializer,
    InvestigationTypeSerializer,
    ReferralTypeSerializer,
    TreatmentTypeSerializer,
)
from rules.engine import RuleEngine


class RecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Возвращает готовый набор рекомендаций по коду диагноза.
    """
    queryset = (
        Recommendation.objects
        .select_related("icd_code")
        .prefetch_related("investigations", "referrals", "treatments")
    )
    serializer_class   = RecommendationSerializer
    permission_classes = [IsAuthenticated]
    lookup_field       = "icd_code__code"
    lookup_url_kwarg   = "code"

    def retrieve(self, request, *args, **kwargs):
        code = kwargs.get(self.lookup_url_kwarg)
        patient = request.user

        rec = RuleEngine.apply(code, patient)
        if not rec:
            return Response(
                {"detail": f"Recommendation for code '{code}' not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = self.get_serializer(rec)
        return Response(serializer.data)


class ICDCodeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Справочник кодов МКБ-10.
    GET /api/icd-codes/          — список всех кодов
    GET /api/icd-codes/{code}/   — детали конкретного кода
    """
    queryset = ICDCode.objects.all()
    serializer_class = ICDCodeSerializer
    lookup_field = 'code'


class InvestigationTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Справочник типов исследований.
    GET /api/investigation-types/
    GET /api/investigation-types/{pk}/
    """
    queryset = InvestigationType.objects.all()
    serializer_class = InvestigationTypeSerializer


class ReferralTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Справочник направлений на консультацию.
    GET /api/referral-types/
    GET /api/referral-types/{pk}/
    """
    queryset = ReferralType.objects.all()
    serializer_class = ReferralTypeSerializer


class TreatmentTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Справочник схем лечения / препаратов.
    GET /api/treatment-types/
    GET /api/treatment-types/{pk}/
    """
    queryset = TreatmentType.objects.all()
    serializer_class = TreatmentTypeSerializer