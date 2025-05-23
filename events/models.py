from django.db import models
from django.conf import settings

class Event(models.Model):
    trace_id    = models.UUIDField(db_index=True, editable=False)
    occurred_at = models.DateTimeField(auto_now_add=True)
    actor       = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL
    )
    event_type  = models.CharField(max_length=64)
    payload     = models.JSONField()
    context     = models.JSONField(blank=True, default=dict)

    class Meta:
        ordering = ["-occurred_at"]
