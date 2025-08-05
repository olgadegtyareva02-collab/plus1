# clinics/admin.py

from django.contrib import admin
from .models import ClinicRequest, Clinic, Position, WorkingLocation

@admin.register(ClinicRequest)
class ClinicRequestAdmin(admin.ModelAdmin):
    """
    Конфигурация админки для обработки заявок:
    - отображаем основные поля,
    - фильтруем по статусу,
    - запрещаем редактировать/удалять заявку, если по ней уже создано Clinic.
    """
    list_display = ("registry_number", "full_name", "status", "processed_at", "processed_by")
    list_filter = ("status",)
    search_fields = ("registry_number", "full_name", "license_number", "email")

    def has_change_permission(self, request, obj=None):
        # Запрещаем изменять заявку, если у неё уже есть связанная Clinic
        if obj is not None and hasattr(obj, "clinic"):
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        # Запрещаем удалять заявку, если у неё уже есть связанная Clinic
        if obj is not None and hasattr(obj, "clinic"):
            return False
        return super().has_delete_permission(request, obj)


@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    """
    Конфигурация админки для создания Clinic:
    - в поле registry_number показываем только ЗАЯВКИ со статусом APPROVED,
      и исключаем те, что уже привязаны к какой-либо Clinic.
    """
    list_display = ("name", "registry_number", "created_at")
    search_fields = ("name", "registry_number__registry_number", "address", "phone", "email")

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "registry_number":
            from .models import ClinicRequest
            # Собираем все заявки, которые уже «заняты» (у которых есть Clinic)
            used_ids = Clinic.objects.all().values_list("registry_number_id", flat=True)
            # Оставляем только APPROVED-заявки, которые ещё не использованы
            kwargs["queryset"] = ClinicRequest.objects.filter(
                status="APPROVED"
            ).exclude(id__in=used_ids)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ("title",)


@admin.register(WorkingLocation)
class WorkingLocationAdmin(admin.ModelAdmin):
    list_display = ("clinic", "title", "modality")
    list_filter = ("clinic", "modality")
