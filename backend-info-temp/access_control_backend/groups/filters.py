import django_filters
from .models import Group

class GroupFilter(django_filters.FilterSet):
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    has_applications = django_filters.BooleanFilter(method='filter_has_applications')
    
    class Meta:
        model = Group
        fields = ['name']
    
    def filter_has_applications(self, queryset, name, value):
        if value:
            return queryset.filter(applications__isnull=False).distinct()
        return queryset.filter(applications__isnull=True)