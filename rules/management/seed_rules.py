import os
from django.core.management.base import BaseCommand
from django.conf import settings
from rules.models import Rule
from bioportal_client import BioportalClient

class Command(BaseCommand):
    help = (
        "Заполняет Rule.triggers через BioPortal HPO.has_phenotype. "
        "Для каждого Rule берётся правило.snomed_code как HPO-ID →"
        "get_hpo_findings() → rule.triggers."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--force', action='store_true',
            help='Перезаписать существующее поле triggers (по умолчанию пропускаем).'
        )

    def handle(self, *args, **options):
        api_key = settings.BIOPORTAL_API_KEY
        client = BioportalClient(api_key)

        qs = Rule.objects.filter(active=True).exclude(snomed_code__exact='')
        total = qs.count()
        updated = 0

        for rule in qs:
            code = rule.code
            hpo_id = rule.snomed_code.strip()  # теперь здесь HPO ID, например "HP_0000819"

            if not hpo_id:
                self.stdout.write(self.style.WARNING(f"[{code}] HPO_ID пустой, пропускаем"))
                continue

            # Если триггеры уже есть и не задан --force, пропускаем
            if rule.triggers and not options['force']:
                self.stdout.write(f"[{code}] triggers уже заполнены, пропускаем (use --force)")
                continue

            try:
                findings = client.get_hpo_findings(hpo_id)
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"[{code}] Ошибка get_hpo_findings({hpo_id}): {e}"))
                continue

            if not findings:
                rule.triggers = []
                rule.save()
                updated += 1
                self.stdout.write(self.style.WARNING(f"[{code}] Нет связанных фенотипов → triggers = []"))
                continue

            triggers = []
            for f in findings:
                label = f.get("label", "").strip()  # это англ. название симптома из HPO
                if label:
                    trig = BioportalClient.to_trigger_word(label)
                    triggers.append(trig)

            triggers = sorted(set(triggers))
            rule.triggers = triggers
            rule.save()
            updated += 1
            self.stdout.write(self.style.SUCCESS(
                f"[{updated}/{total}] Rule {code}: сохранено {len(triggers)} trigger-слов"
            ))

        self.stdout.write(self.style.NOTICE(f"Готово. Всего правил: {total}, обновлено: {updated}"))