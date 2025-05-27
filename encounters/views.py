from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime

from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from accounts.permissions import IsHealthWorkerOrAdmin
from .models import Encounter
from .serializers import EncounterSer
from .utils import load_recommendations
from scheduling.models import HealthWorkerSlot, HealthWorkerBooking


def unique_in_order(seq):
    seen = set()
    for x in seq:
        if x not in seen:
            seen.add(x)
            yield x


class EncounterViewSet(ModelViewSet):
    """
    ViewSet для модели Encounter:
    - стандартные CRUD операции;
    - назначение будущего приёма (assign_visit);
    - раздел «Заключение» (conclusion) с GET/POST для диагнозов,
      исследований, направлений, рекомендаций и текста feedback.
    """
    queryset = Encounter.objects.select_related(
        "patient", "health_worker", "clinic"
    )
    serializer_class = EncounterSer
    permission_classes = [IsAuthenticated, IsHealthWorkerOrAdmin]

    @action(detail=True, methods=["post"], url_path="assign_visit")
    def assign_visit(self, request, pk=None):
        """
        POST /encounters/{pk}/assign_visit/
        Назначить пациенту будущий визит в рамках текущего приёма.
        Ожидает JSON:
          {
            "start_time": "YYYY-MM-DDThh:mm:ssZ",
            "end_time":   "YYYY-MM-DDThh:mm:ssZ"
          }
        """
        encounter = get_object_or_404(self.get_queryset(), pk=pk)
        if encounter.status != Encounter.STATUS_OPEN:
            return Response(
                {"detail": "Визит уже закрыт или отменён."},
                status=status.HTTP_400_BAD_REQUEST
            )

        start = request.data.get("start_time")
        end = request.data.get("end_time")
        start_dt = parse_datetime(start)
        end_dt = parse_datetime(end)
        if not start_dt or not end_dt or start_dt >= end_dt:
            return Response(
                {"detail": "Неправильный формат или порядок дат."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Создаём слот у врача
        slot = HealthWorkerSlot.objects.create(
            health_worker=encounter.health_worker,
            clinic=encounter.clinic,
            start_time=start_dt,
            end_time=end_dt,
            created_by=request.user
        )
        # Бронируем пациента
        booking = HealthWorkerBooking.objects.create(
            slot=slot,
            encounter=encounter,
            patient=encounter.patient
        )

        return Response(
            {"slot_id": slot.id, "booking_id": booking.id},
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=["get", "post"], url_path="conclusion")
    def conclusion(self, request, pk=None):
        """
        GET  /encounters/{pk}/conclusion/:
            Возвращает текущие данные раздела «Заключение»:
            диагнозы + мастер-данные, исследования, направления,
            рекомендации по лечению и текст feedback.

        POST /encounters/{pk}/conclusion/:
            Принимает JSON:
            {
              "diagnoses": [{ "code": str, "confirmed": bool }, ...],
              "instrumental": [str, ...],
              "specialist_referrals": [str, ...],
              "treatments": [{ "code": str, "comment": str }, ...],
              "feedback": str
            }
            Перезаписывает все связанные записи и сохраняет feedback.
        """
        encounter = get_object_or_404(self.get_queryset(), pk=pk)
        recs = load_recommendations()

#убираем дубликаты

        if request.method == "POST":
            data = request.data

            # Инструментальные исследования
            encounter.instr_studies.all().delete()
            all_inv = []
            for code in diag_codes:
                all_inv.extend(recs.get(code, {}).get("invest", []))
            for inv_code in unique_in_order(all_inv):
                rubric = ""
                for code in diag_codes:
                    if inv_code in recs.get(code, {}).get("invest", []):
                        rubric = recs[code].get("rubricator_url", "")
                        break
                encounter.instr_studies.create(
                    code=inv_code,
                    label=inv_code,
                    rubric_url=rubric
                )

            # Направления к специалистам
            encounter.spec_referrals.all().delete()
            all_refs = []
            for code in diag_codes:
                all_refs.extend(recs.get(code, {}).get("referrals", []))
            for ref_code in unique_in_order(all_refs):
                rubric = ""
                for code in diag_codes:
                    if ref_code in recs.get(code, {}).get("referrals", []):
                        rubric = recs[code].get("rubricator_url", "")
                        break
                encounter.spec_referrals.create(
                    code=ref_code,
                    label=ref_code,
                    rubric_url=rubric
                )

            # 4. Лечение
            encounter.treatments.all().delete()
            all_treat = []
            for code in diag_codes:
                all_treat.extend(recs.get(code, {}).get("treatments", []))
            for treat_code in unique_in_order(all_treat):
                comment = ""
                for t in data.get("treatments", []):
                    if t.get("code") == treat_code:
                        comment = t.get("comment", "")
                rubric = ""
                for code in diag_codes:
                    if treat_code in recs.get(code, {}).get("treatments", []):
                        rubric = recs[code].get("rubricator_url", "")
                        break
                encounter.treatments.create(
                    code=treat_code,
                    label=treat_code,
                    comment=comment,
                    rubric_url=rubric
                )

            # 5. Сохраняем текст feedback
            encounter.feedback = data.get("feedback", "")
            encounter.save(update_fields=["feedback"])

            return Response({"status": "saved"}, status=status.HTTP_200_OK)

        # GET: собираем текущие данные
        diagnoses = []
        for d in encounter.diagnoses.all():
            master = recs.get(d.code, {})
            diagnoses.append({
                "code": d.code,
                "desc": d.desc,
                "confirmed": d.confirmed,
                "invest": master.get("invest", []),
                "referrals": master.get("referrals", []),
                "treatments": master.get("treatments", []),
                "rubricator_url": master.get("rubricator_url", ""),
            })

        instrumental = list(
            encounter.instr_studies.all().values("code", "label", "rubric_url")
        )
        specialist_referrals = list(
            encounter.spec_referrals.all().values("code", "label", "rubric_url")
        )
        treatments = list(
            encounter.treatments.all().values("code", "label", "comment", "rubric_url")
        )
        feedback = encounter.feedback

        return Response({
            "diagnoses": diagnoses,
            "instrumental": instrumental,
            "specialist_referrals": specialist_referrals,
            "treatments": treatments,
            "feedback": feedback,
        }, status=status.HTTP_200_OK)