from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """
    Allows access only to users with the 'admin' role.
    """
    message = "You must be an admin to perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "admin"
        )


class IsAnalystOrAdmin(BasePermission):
    """
    Allows access to users with 'analyst' or 'admin' role.
    """
    message = "You must be an analyst or admin to perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ("analyst", "admin")
        )


class IsViewerOrAbove(BasePermission):
    """
    Allows access to any authenticated user regardless of role.
    """
    message = "Authentication credentials were not provided or are invalid."

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
