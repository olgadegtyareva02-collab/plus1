from django.core.management.base import BaseCommand
from rules.models import Rule
from rules.bioportal import BioportalClient
import logging

logger = logging.getLogger(__name__)

# Mapping ICD-10 codes to English names for annotation
ENGLISH_MAP = {
    'I10': 'Essential hypertension',
    'M05.9': 'Rheumatoid arthritis with rheumatoid factor, unspecified',
    'O24.4': 'Gestational diabetes mellitus'
}

# Blacklist for overly generic annotation matches
BLACKLIST = {'PATIENT', 'DIAGNOSED'}

class Command(BaseCommand):
    help = 'Seed Rule.triggers by annotating disease names with BioPortal API (excludes L12.0)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force', action='store_true',
            help='Re-annotate and overwrite existing triggers'
        )
        parser.add_argument(
            '--ontologies', type=str, default='SNOMEDCT,NCIT',
            help='Comma-separated list of ontologies'
        )
        parser.add_argument(
            '--include-synonyms', action='store_true',
            help='Include synonyms in annotation'
        )
        parser.add_argument(
            '--longest-only', action='store_true', dest='longest_only',
            help='Only use longest match in annotations'
        )

    def handle(self, *args, **options):
        client = BioportalClient()
        ontologies = options['ontologies'].split(',') if options['ontologies'] else None
        exclude_synonyms = not options['include_synonyms']
        longest_only = options['longest_only']

        rules = Rule.objects.exclude(code='L12.0')
        total = rules.count()
        updated = 0

        for rule in rules:
            if rule.triggers and not options['force']:
                logger.debug(f"Skipping rule {rule.code}: triggers present")
                continue

            # Build annotation text
            eng_name = ENGLISH_MAP.get(rule.code, rule.name)
            description = getattr(rule, 'description', '') or ''
            text_parts = [eng_name]
            if description:
                text_parts.append(description)
            text = '. '.join(text_parts)

            annotations = client.annotate_text(
                text=text,
                ontologies=ontologies,
                exclude_synonyms=exclude_synonyms,
                longest_only=longest_only,
            )

            # Collect raw triggers: prefLabel and annotation text
            raw_triggers = set()
            for entry in annotations:
                # preferred label if provided
                pref = entry.get('annotatedClass', {}).get('prefLabel')
                if pref and pref.upper() not in BLACKLIST:
                    raw_triggers.add(pref)
                # matched text snippets
                for ann in entry.get('annotations', []):
                    txt = ann.get('text')
                    if txt and txt.upper() not in BLACKLIST:
                        raw_triggers.add(txt)

            # Filter out single-word triggers, keep multi-word phrases
            final_triggers = {t for t in raw_triggers if len(t.split()) > 1}

            rule.triggers = list(final_triggers)
            rule.save()
            updated += 1
            self.stdout.write(
                self.style.SUCCESS(f"[{updated}/{total}] Rule {rule.code}: {len(final_triggers)} triggers")
            )

        self.stdout.write(
            self.style.NOTICE(
                f"Done. Processed {total} rules (excluding L12.0), updated {updated}."
            )
        )
