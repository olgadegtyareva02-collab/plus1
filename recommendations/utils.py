import os
import json
from django.conf import settings

def load_recommendations():
    """
    Возвращает словарь:
      {
        "I10": {
          "desc": "...",
          "invest": [...],
          "referrals": [...],
          "treatments": [...],
          "rubricator_url": "...",
          "triggers": [...],
        },
        "E11": { … },
        …
      }
    """
    path = os.path.join(settings.BASE_DIR, "data", "recommendations.json")
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # raw["diagnoses"] — это список объектов-диагнозов
    diagnoses_list = raw.get("diagnoses", [])
    diagnoses_dict = {}
    for item in diagnoses_list:
        code = item.get("icd10_code")
        if not code:
            continue
        info = item.copy()
        info.pop("icd10_code", None)
        diagnoses_dict[code] = info

    return diagnoses_dict
