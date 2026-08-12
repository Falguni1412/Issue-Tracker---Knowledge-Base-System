import logging
from django.db.models import Count, Avg, Q, F, ExpressionWrapper, DurationField
from django.db.models.functions import TruncDate, TruncWeek
from django.utils import timezone
from datetime import timedelta
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.issues.models import Issue
from apps.knowledge.models import Article
from apps.accounts.models import User
from apps.activity.models import ActivityLog
from apps.activity.serializers import ActivityLogSerializer
from apps.accounts.serializers import UserBriefSerializer

logger = logging.getLogger('apps.dashboard')


class DashboardStatsView(APIView):
    """
    GET /api/dashboard/stats/
    Returns all KPIs needed for the command-center dashboard.
    Optimised: 6 queries total using aggregate/annotate.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()
        user = request.user

        # ── Issue KPIs ──
        base_qs = Issue.objects.filter(is_deleted=False)

        totals = base_qs.aggregate(
            total_open=Count('id', filter=Q(status__in=['open', 'in_progress', 'pending', 'reopened'])),
            total_critical=Count('id', filter=Q(priority='critical', status__in=['open', 'in_progress', 'pending'])),
            total_resolved_today=Count('id', filter=Q(resolved_at__date=now.date())),
            total_closed=Count('id', filter=Q(status='closed')),
            total_all=Count('id'),
        )

        assigned_to_me = base_qs.filter(
            assignee=user,
            status__in=['open', 'in_progress', 'pending', 'reopened']
        ).count()

        overdue_count = base_qs.filter(
            due_date__lt=now
        ).exclude(status__in=['resolved', 'closed']).count()

        # ── Recent resolved (last 5) ──
        recently_resolved = base_qs.filter(
            status='resolved'
        ).select_related('assignee', 'category').order_by('-resolved_at')[:5]

        from apps.issues.serializers import IssueListSerializer
        recently_resolved_data = IssueListSerializer(
            recently_resolved, many=True, context={'request': request}
        ).data

        # ── Resolution trend (last 14 days) ──
        two_weeks_ago = now - timedelta(days=14)
        trend = (
            base_qs
            .filter(resolved_at__gte=two_weeks_ago)
            .annotate(day=TruncDate('resolved_at'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
        )

        # ── KB stats ──
        kb_stats = Article.objects.aggregate(
            total_published=Count('id', filter=Q(status='published')),
            total_views=Count('view_count'),
        )

        # ── Average resolution time (hours) ──
        avg_resolution = base_qs.filter(
            resolved_at__isnull=False
        ).annotate(
            resolution_duration=ExpressionWrapper(
                F('resolved_at') - F('created_at'),
                output_field=DurationField()
            )
        ).aggregate(avg=Avg('resolution_duration'))

        avg_hours = None
        if avg_resolution['avg']:
            avg_hours = round(avg_resolution['avg'].total_seconds() / 3600, 1)

        # ── Recent activity ──
        recent_activity = ActivityLog.objects.select_related('user', 'issue').order_by('-created_at')[:10]

        return Response({
            'success': True,
            'data': {
                'kpis': {
                    'total_open': totals['total_open'],
                    'total_critical': totals['total_critical'],
                    'assigned_to_me': assigned_to_me,
                    'overdue': overdue_count,
                    'resolved_today': totals['total_resolved_today'],
                    'total_issues': totals['total_all'],
                    'avg_resolution_hours': avg_hours,
                    'kb_articles': kb_stats['total_published'],
                },
                'recently_resolved': recently_resolved_data,
                'resolution_trend': list(trend),
                'recent_activity': ActivityLogSerializer(
                    recent_activity, many=True, context={'request': request}
                ).data,
            }
        })


class TeamWorkloadView(APIView):
    """
    GET /api/dashboard/team-workload/
    Per-developer issue counts, resolution times, and overdue counts.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()

        workload = (
            User.objects
            .filter(is_active=True)
            .annotate(
                open_issues=Count(
                    'assigned_issues',
                    filter=Q(assigned_issues__status__in=['open', 'in_progress', 'pending'],
                             assigned_issues__is_deleted=False)
                ),
                resolved_issues=Count(
                    'assigned_issues',
                    filter=Q(assigned_issues__status='resolved',
                             assigned_issues__is_deleted=False)
                ),
                critical_issues=Count(
                    'assigned_issues',
                    filter=Q(assigned_issues__priority='critical',
                             assigned_issues__status__in=['open', 'in_progress'],
                             assigned_issues__is_deleted=False)
                ),
                overdue_issues=Count(
                    'assigned_issues',
                    filter=Q(assigned_issues__due_date__lt=now,
                             assigned_issues__is_deleted=False) &
                           ~Q(assigned_issues__status__in=['resolved', 'closed'])
                ),
            )
            .filter(open_issues__gt=0)
            .order_by('-open_issues')
        )

        data = []
        for user in workload:
            data.append({
                'user': UserBriefSerializer(user, context={'request': request}).data,
                'open_issues': user.open_issues,
                'resolved_issues': user.resolved_issues,
                'critical_issues': user.critical_issues,
                'overdue_issues': user.overdue_issues,
            })

        return Response({'success': True, 'data': data})


class ProductivityTrendsView(APIView):
    """
    GET /api/dashboard/trends/
    Weekly resolution counts, status breakdown, priority distribution.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()
        thirty_days_ago = now - timedelta(days=30)

        base_qs = Issue.objects.filter(is_deleted=False)

        # Issues created per day (last 30 days)
        created_trend = (
            base_qs
            .filter(created_at__gte=thirty_days_ago)
            .annotate(day=TruncDate('created_at'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
        )

        # Issues resolved per day (last 30 days)
        resolved_trend = (
            base_qs
            .filter(resolved_at__gte=thirty_days_ago)
            .annotate(day=TruncDate('resolved_at'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
        )

        # Status distribution
        status_dist = (
            base_qs
            .values('status')
            .annotate(count=Count('id'))
            .order_by('status')
        )

        # Priority distribution
        priority_dist = (
            base_qs
            .filter(status__in=['open', 'in_progress', 'pending'])
            .values('priority')
            .annotate(count=Count('id'))
            .order_by('priority')
        )

        # Category distribution
        category_dist = (
            base_qs
            .filter(category__isnull=False)
            .values('category__name', 'category__color')
            .annotate(count=Count('id'))
            .order_by('-count')[:8]
        )

        return Response({
            'success': True,
            'data': {
                'created_trend': list(created_trend),
                'resolved_trend': list(resolved_trend),
                'status_distribution': list(status_dist),
                'priority_distribution': list(priority_dist),
                'category_distribution': list(category_dist),
            }
        })
