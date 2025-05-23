from django.db import models
from django.conf import settings
from django.contrib.auth.models import (
    AbstractBaseUser, PermissionsMixin, BaseUserManager
)
from django.utils import timezone
import hashlib
import secrets


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("role", "ADMIN")
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ("ADMIN", "Admin"),
        ("HEALTHWORKER", "HealthWorker"),
        ("PATIENT", "Patient"),
        ("SCHEDULER", "Scheduler"),
    ]

    email       = models.EmailField(unique=True)
    phone       = models.CharField(max_length=15, unique=True, null=True, blank=True)
    role        = models.CharField(max_length=15, choices=ROLE_CHOICES)
    is_active   = models.BooleanField(default=True)
    is_staff    = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["role"]

    objects = UserManager()

    def __str__(self):
        return f"{self.email} ({self.role})"


class OneTimeCode(models.Model):
    PURPOSES = [
        ("LOGIN", "Login"),
        ("PWD_RESET", "PasswordReset"),
    ]

    user       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    purpose    = models.CharField(max_length=10, choices=PURPOSES)
    code_hash  = models.CharField(max_length=64)
    expires_at = models.DateTimeField()
    attempts   = models.PositiveSmallIntegerField(default=0)
    is_used    = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def create_for(user, purpose, ttl=5):
        raw = str(secrets.randbelow(900000) + 100000)
        h = hashlib.sha256((raw + user.email).encode()).hexdigest()
        OneTimeCode.objects.create(
            user=user,
            purpose=purpose,
            code_hash=h,
            expires_at=timezone.now() + timezone.timedelta(minutes=ttl)
        )
        return raw


class HealthWorkerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={"role": "HEALTHWORKER"},
        related_name="healthworker_profile"
    )
    clinic = models.ForeignKey(
        "clinics.Clinic",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="healthworker_profiles"
    )
    specialties = models.ManyToManyField(
        "clinics.Position",
        blank=True
    )

    def __str__(self):
        return f"HealthWorkerProfile of {self.user.email}"


class PatientProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={"role": "PATIENT"},
        related_name="patient_profile"
    )
    address = models.CharField(
        max_length=256,
        blank=True,
        help_text="Домашний адрес пациента"
    )
    clinics = models.ManyToManyField(
        "clinics.Clinic",
        blank=True,
        help_text="Список клиник, к которым прикреплён пациент"
    )
    insurance_policy = models.CharField(
        max_length=16,
        unique=True,
        help_text="Номер страхового полиса (16 символов)"
    )

    def __str__(self):
        return f"PatientProfile of {self.user.email}"
