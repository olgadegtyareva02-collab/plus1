import json
import os
from pathlib import Path
from django.conf import settings

# Кэшируем один раз при первом обращении
_RECOMMENDATIONS_CACHE = None

def load_recommendations() -> dict[str, dict]:
    """
    Загружает data/recommendations.json и возвращает словарь вида:
        {
          "<icd10_code>": {
              "desc": "...",
              "invest": [...],
              "referrals": [...],
              "treatments": [...],
              "rubricator_url": "...",
              "triggers": [...],
          },
          ...
        }
    """
    global _RECOMMENDATIONS_CACHE
    if _RECOMMENDATIONS_CACHE is None:
        # 1) Правильный путь к файлу: BASE_DIR/data/recommendations.json
        path = Path(settings.BASE_DIR) / "data" / "recommendations.json"
        if not path.exists():
            raise FileNotFoundError(f"Не найден {path}")

        with open(path, encoding="utf-8") as f:
            raw = json.load(f)  # raw — это список dict-объектов

        # 2) Переназначаем в словарь по ключу "icd10_code" (а не "code")
        _RECOMMENDATIONS_CACHE = {
            item["icd10_code"]: {
                "desc": item.get("desc", ""),
                "invest": item.get("invest", []),
                "referrals": item.get("referrals", []),
                "treatments": item.get("treatments", []),
                "rubricator_url": item.get("rubricator_url", ""),
                "triggers": item.get("triggers", []),
            }
            for item in raw
            if item.get("icd10_code")
        }
    return _RECOMMENDATIONS_CACHE
