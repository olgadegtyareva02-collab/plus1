# recommendations/management/commands/load_recommendations.py

import os
import json
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from recommendations.models import Recommendation


class Command(BaseCommand):
    help = "Загружает содержимое data/recommendations.json в таблицу Recommendation"

    def handle(self, *args, **options):
        # 1) Путь до JSON-файла
        path = os.path.join(settings.BASE_DIR, "data", "recommendations.json")
        if not os.path.exists(path):
            raise CommandError(f"Файл не найден: {path}")

        self.stdout.write(f"Читаем {path}...")
        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except json.JSONDecodeError as e:
            raise CommandError(f"Ошибка при разборе JSON: {e}")

        diagnoses_list = raw.get("diagnoses")
        if diagnoses_list is None:
            raise CommandError("В JSON нет ключа 'diagnoses' или он пустой")

        created_count = 0
        updated_count = 0

        for item in diagnoses_list:
            code = item.get("icd10_code")
            if not code:
                self.stdout.write(self.style.WARNING(
                    f"Пропускаем объект без icd10_code: {item}"
                ))
                continue

            # Ищем либо создаём запись с таким icd10_code
            rec_obj, is_created = Recommendation.objects.get_or_create(icd10_code=code)
            # Обновляем/заполняем остальные поля:
            rec_obj.desc = item.get("desc", "")
            rec_obj.invest = item.get("invest", [])
            rec_obj.referrals = item.get("referrals", [])
            rec_obj.treatments = item.get("treatments", [])
            rec_obj.rubricator_url = item.get("rubricator_url", "")
            rec_obj.triggers = item.get("triggers", [])
            rec_obj.save()

            if is_created:
                created_count += 1
                action = "Создано"
            else:
                updated_count += 1
                action = "Обновлено"

            self.stdout.write(f"{action}: {code}")

        self.stdout.write(self.style.SUCCESS(
            f"Загрузка завершена. Создано: {created_count}, Обновлено: {updated_count}."
        ))
