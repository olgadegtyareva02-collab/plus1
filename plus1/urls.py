# plus1/urls.py

from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse
from rest_framework.routers import DefaultRouter

from accounts.views import OTPRequest, OTPVerify, UserViewSet
from scheduling.views import (
    InvestigationSlotViewSet,
    InvestigationBookingViewSet,
    HealthWorkerSlotViewSet,
    HealthWorkerBookingViewSet,
    InvestigationResultFileViewSet,
)
from encounters.views import EncounterViewSet
from diagnosis.views import DiagnosisSuggest

# Инициализация DRF-роутера
router = DefaultRouter()
# Пользователи
router.register(r"users", UserViewSet, basename="users")
# Встречи
router.register(r"encounters", EncounterViewSet, basename="encounters")
# Слоты и брони для приёма врачей
router.register(r"hw-slots", HealthWorkerSlotViewSet, basename="hw-slots")
router.register(r"hw-bookings", HealthWorkerBookingViewSet, basename="hw-bookings")
# Слоты и брони для исследований
router.register(r"investigation-slots", InvestigationSlotViewSet, basename="investigation-slots")
router.register(r"investigation-bookings", InvestigationBookingViewSet, basename="investigation-bookings")
# Файлы результатов исследований
router.register(r"investigation-results", InvestigationResultFileViewSet, basename="investigation-results")


def api_root(request):
    html = """
    <h1>API plus1</h1>
    <ul>
      <li><a href="/otp/request/">OTP Request</a></li>
      <li><a href="/otp/verify/">OTP Verify</a></li>
      <li><a href="/admin/">Django Admin</a></li>
      <li><a href="/users/">Users</a></li>
      <li><a href="/encounters/">Encounters</a></li>
      <li><a href="/hw-slots/">Health Worker Slots</a></li>
      <li><a href="/hw-bookings/">Health Worker Bookings</a></li>
      <li><a href="/investigation-slots/">Investigation Slots</a></li>
      <li><a href="/investigation-bookings/">Investigation Bookings</a></li>
      <li><a href="/investigation-results/">Investigation Results Files</a></li>
      <li><a href="/diagnosis/suggest/">Diagnosis Suggest</a></li>
      <li><a href="/api/recommendations/">Recommendations</a></li>
    </ul>
    """
    return HttpResponse(html)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("otp/request/", OTPRequest.as_view(), name="otp-request"),
    path("otp/verify/", OTPVerify.as_view(), name="otp-verify"),
    path("", include(router.urls)),
    path("api/", api_root, name="api-root"),
    path("api-auth/", include("rest_framework.urls")),
    path("diagnosis/suggest/", DiagnosisSuggest.as_view(), name="diag-suggest"),
    path("api/recommendations/", include("recommendations.urls")),
    path("", include(router.urls)),
]
