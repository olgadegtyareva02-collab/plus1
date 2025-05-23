from events.services import EventBus
from .models import Rule
from recommendations.models import Recommendation

class RuleEngine:
    @staticmethod
    def apply(icd_code: str, patient):
        """
        Выполняет правило по коду ICD, возвращая первую рекомендацию из actions и логируя start/end.
        """
        ev = EventBus.publish(
            event_type="rule_engine.start",
            payload={"icd_code": icd_code, "patient_id": getattr(patient, 'id', None)},
            actor=getattr(patient, 'user', None) or patient
        )

        rule = Rule.objects.filter(code__iexact=icd_code, active=True).first()
        rec = None
        if rule and rule.actions:
            rec = Recommendation.objects.filter(pk=rule.actions[0]).first()

        EventBus.publish(
            event_type="rule_engine.end",
            payload={
                "rule_id": getattr(rule, 'id', None),
                "recommendation_id": getattr(rec, 'id', None)
            },
            actor=ev.actor,
            trace_id=ev.trace_id
        )
        return rec

    @staticmethod
    def suggest_diagnoses(anamnesis_text: str) -> list:
        """
        Предлагает список ICD-кодов на основе наличия любых триггерных слов в тексте анамнеза.
        """
        suggestions = []
        text = anamnesis_text.lower()
        for rule in Rule.objects.filter(active=True):
            for trig in rule.triggers:
                if isinstance(trig, str) and trig.lower() in text:
                    suggestions.append(rule.code)
                    break
        return sorted(set(suggestions))
