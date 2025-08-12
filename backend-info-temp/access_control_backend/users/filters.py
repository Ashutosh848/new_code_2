import django_filters
from .models import User

class UserFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(choices=User.STATUS_CHOICES)
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    has_roles = django_filters.BooleanFilter(method='filter_has_roles')
    
    class Meta:
        model = User
        fields = ['status', 'is_active']
    
    def filter_has_roles(self, queryset, name, value):
        if value:
            return queryset.filter(roles__isnull=False).distinct()
        return queryset.filter(roles__isnull=True)