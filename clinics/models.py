from django.db import models
from django.conf import settings

class ClinicRequest(models.Model):
    STATUS = [
        ("PENDING",  "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]
    registry_number    = models.CharField(max_length=20, unique=True)
    full_name          = models.CharField(max_length=256)
    license_number     = models.CharField(max_length=22)
    license_issue_date = models.DateField()
    email              = models.EmailField()
    phone              = models.CharField(max_length=15)
    status             = models.CharField(
                            max_length=10, choices=STATUS, default="PENDING")
    created_at   = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        limit_choices_to={"role": "ADMIN"}
    )

class Clinic(models.Model):
    registry_number = models.OneToOneField(
        ClinicRequest, on_delete=models.PROTECT)
    name      = models.CharField(max_length=256)
    address   = models.CharField(max_length=256)
    phone     = models.CharField(max_length=15)
    email     = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)

class Position(models.Model):
    title = models.CharField(max_length=64, unique=True)

class WorkingLocation(models.Model):
    MODALITY = [
        ("ROOM", "Room"),
        ("US",   "Ultrasound"),
        ("LAB",  "Lab"),
    ]
    clinic   = models.ForeignKey(Clinic, on_delete=models.CASCADE)
    title    = models.CharField(max_length=64)
    modality = models.CharField(max_length=8, choices=MODALITY)
    
    class Meta:
        unique_together = ("clinic", "title")
