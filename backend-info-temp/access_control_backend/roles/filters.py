import django_filters
from .models import Role

class RoleFilter(django_filters.FilterSet):
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    has_permissions = django_filters.BooleanFilter(method='filter_has_permissions')
    
    class Meta:
        model = Role
        fields = ['name']
    
    def filter_has_permissions(self, queryset, name, value):
        if value:
            return queryset.filter(permissions__isnull=False).distinct()
        return queryset.filter(permissions__isnull=True)
