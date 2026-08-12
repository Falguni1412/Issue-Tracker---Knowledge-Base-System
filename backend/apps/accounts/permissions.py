from rest_framework.permissions import BasePermission
from .models import Role


class IsAdminUser(BasePermission):
    """Only admins can access."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == Role.ADMIN


class IsAdminOrDeveloper(BasePermission):
    """Admins and developers can access."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in [Role.ADMIN, Role.DEVELOPER]


class IsAdminOrSelf(BasePermission):
    """Admins can access all; users can only access their own records."""
    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if request.user.role == Role.ADMIN:
            return True
        return obj == request.user


class CanManageIssues(BasePermission):
    """Admins, developers, and support engineers can manage issues."""
    message = 'You do not have permission to manage issues.'

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return request.user.role in [Role.ADMIN, Role.DEVELOPER, Role.SUPPORT]


class ReadOnly(BasePermission):
    """Read-only access for any authenticated user."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.method in ('GET', 'HEAD', 'OPTIONS')
