from rest_framework import permissions
from django.contrib.auth.models import Permission

class RoleBasedPermission(permissions.BasePermission):
    """Custom permission class that checks user roles and permissions."""
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superusers can access everything
        if request.user.is_superuser:
            return True
        
        # Check if user has required permissions through roles
        user_permissions = self.get_user_permissions(request.user)
        required_permission = self.get_required_permission(request, view)
        
        return required_permission in user_permissions
    
    def get_user_permissions(self, user):
        """Get all permissions for a user through their roles."""
        permissions = set()
        for role in user.roles.all():
            for permission in role.permissions.all():
                permissions.add(f"{permission.content_type.app_label}.{permission.codename}")
        return permissions
    
    def get_required_permission(self, request, view):
        """Determine required permission based on request method and view."""
        model_name = getattr(view, 'queryset', None)
        if model_name:
            model_name = model_name.model._meta.model_name
        else:
            model_name = view.__class__.__name__.lower().replace('viewset', '')
        
        action_map = {
            'GET': 'view',
            'POST': 'add',
            'PUT': 'change',
            'PATCH': 'change',
            'DELETE': 'delete',
        }
        
        action = action_map.get(request.method, 'view')
        app_label = getattr(view, 'permission_app_label', 'auth')
        
        return f"{app_label}.{action}_{model_name}"

class IsOwnerOrReadOnly(permissions.BasePermission):
    """Object-level permission to only allow owners to edit objects."""
    
    def has_object_permission(self, request, view, obj):
        # Read permissions for any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions only for owner
        return obj.created_by == request.user if hasattr(obj, 'created_by') else True