import json
from django.core.management.base import BaseCommand
from django.conf import settings
from pathlib import Path

from recommendations.models import (
    ICDCode, InvestigationType, ReferralType,
    TreatmentType, Recommendation
)

DATA_PATH = Path(settings.BASE_DIR) / 'data' / 'recommendations.json'

class Command(BaseCommand):
    help = 'Load recommendations from JSON file'

    def handle(self, *args, **options):
        if not DATA_PATH.exists():
            self.stderr.write(f"❌ File not found: {DATA_PATH}")
            return

        with open(DATA_PATH, encoding='utf-8') as f:
            data = json.load(f)

        for entry in data:
            code = entry.get('code')
            desc = entry.get('desc', '')

            icd, created_icd = ICDCode.objects.get_or_create(
                code=code,
                defaults={'description': desc}
            )

            inv_objs = []
            for name in entry.get('invest', []):
                inv, _ = InvestigationType.objects.get_or_create(name=name)
                inv_objs.append(inv)

            ref_objs = []
            for name in entry.get('referrals', []):
                ref, _ = ReferralType.objects.get_or_create(name=name)
                ref_objs.append(ref)

            treat_objs = []
            for name in entry.get('treatments', []):
                tr, _ = TreatmentType.objects.get_or_create(name=name)
                treat_objs.append(tr)

            rec, created_rec = Recommendation.objects.get_or_create(icd_code=icd)
            rec.investigations.set(inv_objs)
            rec.referrals.set(ref_objs)
            rec.treatments.set(treat_objs)

            status = 'Created' if created_rec else 'Updated'
            self.stdout.write(f"{status} recommendation for {icd.code}")

        self.stdout.write(self.style.SUCCESS("✅ All recommendations loaded!"))
