from django.shortcuts import render

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from rules.engine import RuleEngine

class DiagnosisSuggest(APIView):
    """
    POST /diagnosis/suggest/
    Тело: { "anamnesis": "<текст анамнеза>" }
    Ответ: { "suggestions": ["I10", "J45", ...] }
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        text = request.data.get("anamnesis", "")
        if not text:
            return Response(
                {"detail": "Введите текст анамнеза в поле 'anamnesis'"},
                status=400
            )
        codes = RuleEngine.suggest_diagnoses(text)
        return Response({"suggestions": codes})