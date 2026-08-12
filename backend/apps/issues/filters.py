import django_filters
from .models import Issue


class IssueFilter(django_filters.FilterSet):
    status = django_filters.MultipleChoiceFilter(choices=Issue.Status.choices)
    priority = django_filters.MultipleChoiceFilter(choices=Issue.Priority.choices)
    assignee = django_filters.NumberFilter(field_name='assignee__id')
    reporter = django_filters.NumberFilter(field_name='reporter__id')
    category = django_filters.NumberFilter(field_name='category__id')
    tag = django_filters.CharFilter(field_name='tags__slug', lookup_expr='iexact')
    is_overdue = django_filters.BooleanFilter(method='filter_overdue')
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    due_before = django_filters.DateTimeFilter(field_name='due_date', lookup_expr='lte')
    unassigned = django_filters.BooleanFilter(method='filter_unassigned')

    class Meta:
        model = Issue
        fields = ['status', 'priority', 'assignee', 'reporter', 'category', 'tag']

    def filter_overdue(self, queryset, name, value):
        from django.utils import timezone
        now = timezone.now()
        if value:
            return queryset.filter(
                due_date__lt=now
            ).exclude(status__in=[Issue.Status.RESOLVED, Issue.Status.CLOSED])
        return queryset

    def filter_unassigned(self, queryset, name, value):
        if value:
            return queryset.filter(assignee__isnull=True)
        return queryset.filter(assignee__isnull=False)
