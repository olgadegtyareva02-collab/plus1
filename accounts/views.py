import hashlib
from django.utils import timezone
from django.shortcuts import get_object_or_404

from rest_framework import viewsets, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from rest_framework.renderers import JSONRenderer, BrowsableAPIRenderer

from .models import User, OneTimeCode, PatientProfile
from .serializers import (
    OTPRequestSer, OTPVerifySer,
    UserSerializer, PatientProfileSerializer
)

MAX_ATTEMPTS = 5


class OTPRequest(APIView):
    permission_classes = []       
    renderer_classes   = [JSONRenderer, BrowsableAPIRenderer]

    def post(self, request):
        s = OTPRequestSer(data=request.data)
        s.is_valid(raise_exception=True)

        user = get_object_or_404(User, email=s.validated_data["email"])
        code = OneTimeCode.create_for(user, s.validated_data["purpose"])
        print(f"[DEBUG] OTP for {user.email} = {code}")
        return Response({"detail": "OTP sent"}, status=status.HTTP_201_CREATED)


class OTPVerify(APIView):
    permission_classes = []

    def post(self, request):
        s = OTPVerifySer(data=request.data)
        s.is_valid(raise_exception=True)

        user = get_object_or_404(User, email=s.validated_data["email"])
        otp_q = OneTimeCode.objects.filter(
            user=user,
            purpose=s.validated_data["purpose"],
            is_used=False,
            expires_at__gt=timezone.now()
        )
        otp = otp_q.first()
        if not otp:
            raise ValidationError("Code expired or not found")

        hashed = hashlib.sha256(
            (s.validated_data["code"] + user.email).encode()
        ).hexdigest()
        if hashed != otp.code_hash:
            otp.attempts += 1
            if otp.attempts >= MAX_ATTEMPTS:
                otp.is_used = True
            otp.save(update_fields=["attempts", "is_used"])
            raise ValidationError("Wrong code")

        otp.is_used = True
        otp.save(update_fields=["is_used"])
        return Response({"token": "dummy-jwt"}, status=status.HTTP_200_OK)


class UserViewSet(viewsets.ModelViewSet):

    queryset = User.objects.select_related("patient_profile").all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == "ADMIN":
            return self.queryset
        return self.queryset.filter(pk=user.pk)

    def perform_update(self, serializer):
        serializer.save()
