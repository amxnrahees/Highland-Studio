from rest_framework.permissions import BasePermission


class IsCustomer(BasePermission):
    message = "Only customer accounts can access this endpoint."

    def has_permission(self, request, view) -> bool:
        user = request.user

        if not user or not user.is_authenticated:
            return False

        return not user.is_staff and not user.is_superuser


class IsStaff(BasePermission):
    message = "Only Staff accounts can access this endpoint."

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
            and not request.user.is_superuser
        )
