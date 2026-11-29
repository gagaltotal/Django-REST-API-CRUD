from rest_framework.permissions import BasePermission, SAFE_METHODS


class ReadOnlyOrAdmin(BasePermission):
    """Allow read access to everyone, writes only to staff users."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = getattr(request, "user", None)
        return bool(user and user.is_authenticated and user.is_staff)


class IsOwnerOrAdmin(BasePermission):
    """Object-level: allow read to everyone, writes to staff or the owner.

    Uses ``getattr`` so it never raises ``AttributeError`` on objects that
    have no ``owner`` attribute.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        user = getattr(request, "user", None)
        if not (user and user.is_authenticated):
            return False
        return bool(user.is_staff or getattr(obj, "owner", None) == user)