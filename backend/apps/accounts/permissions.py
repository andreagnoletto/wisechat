"""
Shared permissions for the Chatwoot OSS API.
"""

from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """
    Allow access only to staff / admin users.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_staff


class IsAgentOrAdmin(BasePermission):
    """
    Allow access to any authenticated agent or admin.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
