import uuid
from .models import Event

class EventBus:
    @staticmethod
    def publish(event_type, payload, actor=None, trace_id=None, context=None):
        """
        Публикует событие в таблицу events_event.
        """
        ev = Event.objects.create(
            trace_id = trace_id or uuid.uuid4(),
            actor    = actor,
            event_type = event_type,
            payload  = payload or {},
            context  = context or {}
        )
        return ev
