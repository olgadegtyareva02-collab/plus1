from django.core.management.base import BaseCommand
from rules.models import Rule
from rules.bioportal import BioportalClient
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = (
        "Seed Rule.triggers by annotating rule names/descriptions with BioPortal API."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Re-annotate and overwrite existing triggers'
        )
        parser.add_argument(
            '--ontologies',
            type=str,
            default='SNOMEDCT,NCIT',
            help='Comma-separated list of ontologies to use for annotation'
        )

    def handle(self, *args, **options):
        client = BioportalClient()
        ontologies = options['ontologies'].split(',') if options['ontologies'] else None
        rules = Rule.objects.all()
        total = rules.count()
        updated = 0

        for rule in rules:
            # Пропускаем, если уже есть триггеры и --force не передан
            if rule.triggers and not options['force']:
                logger.debug(f"Skipping rule {rule.code}: triggers already present")
                continue

            # Формируем текст для аннотирования (имя + описание)
            text = f"{rule.code}: {rule.name}"
            if getattr(rule, 'description', None):
                text += f" - {rule.description}"

            annotations = client.annotate_text(
                text=text,
                ontologies=ontologies,
                exclude_synonyms=True,
                longest_only=True
            )

            # Собираем уникальные метки
            triggers = set()
            for ann in annotations:
                label = ann.get('prefLabel')
                if label:
                    triggers.add(label)

            rule.triggers = list(triggers)
            rule.save()
            updated += 1
            self.stdout.write(
                self.style.SUCCESS(
                    f"[{updated}/{total}] Updated rule {rule.code} with {len(triggers)} triggers"
                )
            )

        self.stdout.write(self.style.NOTICE(
            f"Done. Processed {total} rules, updated {updated} of them."
        ))
