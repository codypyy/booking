from rest_framework.permissions import (
    BasePermission,
    SAFE_METHODS
)
from booking.models import ProviderProfile


class IsProviderOrReadOnly(BasePermission):
    message = "You can only modify your own resources."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        if not request.user.is_authenticated:
            return False

        return ProviderProfile.objects.filter(
            user=request.user
        ).exists()

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        
        if obj.provider_id is None:
            return False
        
        return obj.provider.user_id == request.user.id
