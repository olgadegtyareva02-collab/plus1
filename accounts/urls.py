from django.urls import path
from accounts.views import OTPRequest, OTPVerify

urlpatterns = [
    path("otp/request/", OTPRequest.as_view()),
    path("otp/verify/",  OTPVerify.as_view()),
]
