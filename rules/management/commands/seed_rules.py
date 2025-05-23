from django.core.management.base import BaseCommand
from django.conf import settings
from pathlib import Path
import json

from rules.models import Rule
from recommendations.models import Recommendation

class Command(BaseCommand):
    help = "Заполняет правила из data/recommendations.json"

    def handle(self, *args, **options):
        fn = Path(settings.BASE_DIR) / "data" / "recommendations.json"
        if not fn.exists():
            self.stderr.write(f"❌ File not found: {fn}")
            return
        data = json.loads(fn.read_text(encoding="utf-8"))

        for entry in data:
            code = entry["code"]
            recs = Recommendation.objects.filter(icd_code__code=code)
            actions = list(recs.values_list("id", flat=True))
            triggers = [ entry.get("desc", code) ]
            Rule.objects.update_or_create(
                code=code,
                defaults={
                    "name": entry.get("desc", code),
                    "description": entry.get("desc", ""),
                    "condition": {"icd_code": code},
                    "triggers": triggers,
                    "actions": actions,
                    "version": 1,
                    "active": True,
                }
            )
            self.stdout.write(f"Rule for {code}: actions={actions}, triggers={triggers}")

        self.stdout.write(self.style.SUCCESS("✅ All rules loaded!"))