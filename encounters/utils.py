import json
import os
from django.conf import settings

# Кэшируем один раз при первом обращении
_RECOMMENDATIONS_CACHE = None

def load_recommendations():
    global _RECOMMENDATIONS_CACHE
    if _RECOMMENDATIONS_CACHE is None:
        path = os.path.join(settings.BASE_DIR, 'data', 'docx', 'recommendations.json')
        with open(path, encoding='utf-8') as f:
            # Список dict-объектов
            raw = json.load(f)
        # Преобразуем в dict по коду для быстрого доступа
        _RECOMMENDATIONS_CACHE = { item['code']: item for item in raw }
    return _RECOMMENDATIONS_CACHE