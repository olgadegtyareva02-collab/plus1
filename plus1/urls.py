from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse
from rest_framework.routers import DefaultRouter

# Импорты ViewSet'ов и классов обработки
from accounts.views import OTPRequest, OTPVerify, UserViewSet
from scheduling.views import HWSlotViewSet, InvSlotViewSet
from recommendations.views import (
    RecommendationViewSet,
    ICDCodeViewSet,
    InvestigationTypeViewSet,
    ReferralTypeViewSet,
    TreatmentTypeViewSet,
)
from encounters.views import EncounterViewSet
from diagnosis.views import DiagnosisSuggest

# Инициализация DRF DefaultRouter для автоматической генерации URL
router = DefaultRouter()
# Регистрация эндпоинтов для расписания и слотов
router.register(r"hw-slots", HWSlotViewSet, basename="hw-slots")  # слоты медицинских работников
router.register(r"investigation-slots", InvSlotViewSet, basename="inv-slots")  # слоты для исследований
# Эндпоинты для основных сущностей пользователя
router.register(r"users", UserViewSet, basename="users")
# Эндпоинты для рекомендаций по диагностическим кодам
router.register(r"recommendations", RecommendationViewSet, basename="recommendations")
# Эндпоинты для истории встреч/визитов
router.register(r"encounters", EncounterViewSet, basename="encounters")
# Новые эндпоинты для справочников
router.register(r"icd-codes", ICDCodeViewSet, basename="icdcode")  # коды МКБ-10
router.register(r"investigation-types", InvestigationTypeViewSet, basename="investigationtype")  # типы исследований
router.register(r"referral-types", ReferralTypeViewSet, basename="referraltype")  # направления на консультации
router.register(r"treatment-types", TreatmentTypeViewSet, basename="treatmenttype")  # схемы лечения и препараты

# Функция для корневой страницы API, возвращает HTML список основных маршрутов
def api_root(request):
    html = """
    <h1>API plus1</h1>
    <ul>
      <!-- Обработка OTP -->
      <li><a href="/otp/request/">OTP Request</a></li>
      <li><a href="/otp/verify/">OTP Verify</a></li>
      <!-- Админка Django -->
      <li><a href="/admin/">Admin</a></li>
      <!-- Пользователи -->
      <li><a href="/users/">Users</a></li>
      <!-- Слоты -->
      <li><a href="/hw-slots/">Health Worker Slots</a></li>
      <li><a href="/investigation-slots/">Investigation Slots</a></li>
      <!-- Рекомендации и визиты -->
      <li><a href="/recommendations/">Recommendations</a></li>
      <li><a href="/encounters/">Encounters</a></li>
      <!-- Справочники -->
      <li><a href="/icd-codes/">ICD Codes</a></li>
      <li><a href="/investigation-types/">Investigation Types</a></li>
      <li><a href="/referral-types/">Referral Types</a></li>
      <li><a href="/treatment-types/">Treatment Types</a></li>
      <!-- Подсказка диагноза -->
      <li><a href="/diagnosis/suggest/">Diagnosis Suggest</a></li>
    </ul>
    """
    return HttpResponse(html)

# Подключение путей
urlpatterns = [
    # Вход в админку Django
    path("admin/", admin.site.urls),
    # Эндпоинты для OTP (запрос и проверка кода)
    path("otp/request/", OTPRequest.as_view(), name="otp-request"),
    path("otp/verify/",  OTPVerify.as_view(),  name="otp-verify"),

    # Включаем маршруты, сгенерированные DRF DefaultRouter
    path("", include(router.urls)),

    # Страница API root с обзором всех endpoint'ов
    path("api/", api_root, name="api-root"),

    # Маршруты для аутентификации DRF
    path("api-auth/", include("rest_framework.urls")),

    # Дополнительный маршрут для подсказки диагноза на основе введённых данных
    path("diagnosis/suggest/", DiagnosisSuggest.as_view(), name="diag-suggest"),
]
