import django_filters
from .models import Application

class ApplicationFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(choices=Application.STATUS_CHOICES)
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    has_groups = django_filters.BooleanFilter(method='filter_has_groups')
    
    class Meta:
        model = Application
        fields = ['status', 'name']
    
    def filter_has_groups(self, queryset, name, value):
        if value:
            return queryset.filter(groups__isnull=False).distinct()
        return queryset.filter(groups__isnull=True)
