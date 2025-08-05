# diagnosis/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from recommendations.utils import load_recommendations

class DiagnosisSuggest(APIView):
    """
    POST /diagnosis/suggest/
    Ожидает JSON вроде {"icd10_code": "I10"}
    Возвращает рекомендации по этому коду.
    """
    def post(self, request):
        code = request.data.get("icd10_code")
        if not code:
            return Response(
                {"detail": "Не указан icd10_code"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        all_recs = load_recommendations()  # загружаем список словарей из JSON
        # ищем запись, где поле "icd10_code" == code
        match = next((r for r in all_recs if r.get("icd10_code") == code), None)
        if not match:
            return Response(
                {"detail": f"Рекомендации для кода {code} не найдены"}, 
                status=status.HTTP_404_NOT_FOUND
            )

        # из найденного словаря убираем поле "triggers", оставляем остальное
        match.pop("triggers", None)

        return Response(match)
