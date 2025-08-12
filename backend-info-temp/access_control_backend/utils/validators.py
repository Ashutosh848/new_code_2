from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

def validate_role_permissions(user, required_permissions):
    """Validate if user has required permissions through roles."""
    user_permissions = set()
    
    for role in user.roles.all():
        for permission in role.permissions.all():
            user_permissions.add(f"{permission.content_type.app_label}.{permission.codename}")
    
    missing_permissions = set(required_permissions) - user_permissions
    
    if missing_permissions:
        raise ValidationError(
            _('User lacks required permissions: %(permissions)s'),
            params={'permissions': ', '.join(missing_permissions)}
        )

def validate_unique_name(model_class, name, exclude_id=None):
    """Validate that name is unique for the given model."""
    queryset = model_class.objects.filter(name=name)
    if exclude_id:
        queryset = queryset.exclude(id=exclude_id)
    
    if queryset.exists():
        raise ValidationError(
            _('%(model)s with this name already exists.'),
            params={'model': model_class._meta.verbose_name}
        )