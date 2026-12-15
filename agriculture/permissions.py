from rest_framework.permissions import BasePermission, SAFE_METHODS
class FarmDataPermission(BasePermission):
    """Admin/superuser: accès global. Farmer: accès aux objets de ses propres fermes."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff or request.user.is_superuser: return True
        farm = getattr(obj, "farm", None)
        if farm is None and hasattr(obj, "plot"): farm = obj.plot.farm
        if farm is None and hasattr(obj, "anomaly_event"): farm = obj.anomaly_event.plot.farm
        if farm is None and hasattr(obj, "owner"): return obj.owner_id == request.user.id
        return farm is not None and farm.owner_id == request.user.id
