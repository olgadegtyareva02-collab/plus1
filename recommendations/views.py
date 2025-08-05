# recommendations/views.py

import json
from pathlib import Path

from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView


class RecommendationsView(APIView):
    """
    GET /api/recommendations/?icd10_code=<код>&text=<произвольный текст>

    В ответе:
      - если файл не найден или JSON неверен → 404/500
      - если в JSON нет записи по icd10_code → 404
      - если запись есть, но ни одно слово из triggers не найдено в text → 204 No Content
      - иначе → 200 OK + {
            "icd10_code": ...,
            "diagnoses": [...],
            "investigations": [...],
            "consultations": [...],
            "treatment": [...],
            "rubricator_url": "..."
        }
    """
    def get(self, request):
        # 1) Считываем параметры
        icd10_code = request.GET.get('icd10_code', '').strip().upper()
        free_text = request.GET.get('text', '').lower()

        if not icd10_code:
            return Response(
                {'detail': 'Необходимо указать параметр icd10_code.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2) Пробуем открыть JSON-файл
        file_path = Path(settings.BASE_DIR) / 'data' / 'recommendations.json'
        try:
            raw = file_path.read_text(encoding='utf-8')
            all_recs = json.loads(raw)
        except FileNotFoundError:
            return Response(
                {'detail': 'Файл recommendations.json не найден.'},
                status=status.HTTP_404_NOT_FOUND
            )
        except json.JSONDecodeError as e:
            return Response(
                {'detail': f'Некорректный JSON: {e}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # 3) Ищем запись по ключу icd10_code
        entry = all_recs.get(icd10_code)
        if not entry:
            return Response(
                {'detail': f'Рекомендации для кода {icd10_code} не найдены.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # 4) Проверяем триггер-слова в тексте
        #    Разбиваем текст па слова, чтобы искать точное совпадение «word in set»
        text_words = set(free_text.split())

        triggers = entry.get('triggers', [])
        found = False
        for trig in triggers:
            if trig.lower() in text_words:
                found = True
                break

        if not found:
            # код есть, но ни одно триггер-слово не найдено в тексте → 204 No Content
            return Response(status=status.HTTP_204_NO_CONTENT)

        # 5) Формируем выходные блоки
        data = {
            'icd10_code': icd10_code,
            'diagnoses':       entry.get('diagnoses', []),
            'investigations':  entry.get('investigations', []),
            'consultations':   entry.get('consultations', []),
            'treatment':       entry.get('treatment', []),
            'rubricator_url':  entry.get('rubricator_url', ''),
        }
        return Response(data, status=status.HTTP_200_OK)
