from rest_framework.permissions import BasePermission

class IsScheduler(BasePermission):
    """
    Позволяет доступ только пользователям с role=SCHEDULER или ADMIN.
    """
    def has_permission(self, request, view):
        return bool(
            request.user
            and getattr(request.user, "role", None) in ("SCHEDULER", "ADMIN")
        )
        
class IsHealthWorkerOrAdmin(BasePermission):
    """
    Разрешает доступ только аутентифицированным пользователям
    с ролью HEALTHWORKER или ADMIN.
    """
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and
            user.is_authenticated and
            user.role in ("HEALTHWORKER", "ADMIN")
        )
