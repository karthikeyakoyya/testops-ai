from rest_framework.permissions import BasePermission


class IsManager(BasePermission):
    """Only managers can perform destructive/override actions (e.g. re-classifying failures)."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == "manager")


class IsEngineerOrManager(BasePermission):
    """Engineers and managers can create/edit test data; viewers are read-only."""
    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return bool(request.user and request.user.is_authenticated)
        return bool(request.user and request.user.is_authenticated and request.user.role in ("engineer", "manager"))
