import logging
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend

from apps.accounts.permissions import CanManageIssues
from .models import Issue, Comment, Attachment, Category, Tag
from .serializers import (
    IssueListSerializer, IssueDetailSerializer, IssueCreateSerializer,
    CommentSerializer, AttachmentSerializer, CategorySerializer, TagSerializer
)
from .filters import IssueFilter

logger = logging.getLogger('apps.issues')


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            from apps.accounts.permissions import IsAdminOrDeveloper
            return [IsAdminOrDeveloper()]
        return [IsAuthenticated()]


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [SearchFilter]
    search_fields = ['name']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            from apps.accounts.permissions import IsAdminOrDeveloper
            return [IsAdminOrDeveloper()]
        return [IsAuthenticated()]


class IssueViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for issues with custom actions:
    - assign, change_status, resolve, close, reopen, convert_to_kb
    - timeline, comments, attachments
    """
    permission_classes = [CanManageIssues]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = IssueFilter
    search_fields = ['title', 'description', 'reporter__first_name', 'reporter__last_name',
                     'assignee__first_name', 'assignee__last_name', 'tags__name']
    ordering_fields = ['created_at', 'updated_at', 'priority', 'status', 'due_date', 'title']
    ordering = ['-created_at']

    def get_queryset(self):
        return (
            Issue.objects
            .filter(is_deleted=False)
            .select_related('reporter', 'assignee', 'category')
            .prefetch_related('tags')
        )

    def get_serializer_class(self):
        if self.action == 'list':
            return IssueListSerializer
        if self.action == 'create':
            return IssueCreateSerializer
        return IssueDetailSerializer

    def perform_create(self, serializer):
        issue = serializer.save(reporter=self.request.user)
        logger.info(f"Issue #{issue.pk} created by {self.request.user.email}: {issue.title}")
        # Fire activity log signal
        from apps.activity.signals import log_issue_created
        log_issue_created(issue, self.request.user)

    def perform_update(self, serializer):
        old_instance = self.get_object()
        issue = serializer.save()
        logger.info(f"Issue #{issue.pk} updated by {self.request.user.email}")
        from apps.activity.signals import log_issue_updated
        log_issue_updated(old_instance, issue, self.request.user)

    def destroy(self, request, *args, **kwargs):
        issue = self.get_object()
        issue.is_deleted = True
        issue.save()
        logger.info(f"Issue #{issue.pk} soft-deleted by {request.user.email}")
        return Response({'success': True, 'message': 'Issue deleted.'}, status=status.HTTP_200_OK)

    # ──────────────────────────────────────────
    # Custom Actions
    # ──────────────────────────────────────────

    @action(detail=True, methods=['post'], url_path='assign')
    def assign(self, request, pk=None):
        """POST /api/issues/{id}/assign/  — Assign/reassign an issue."""
        issue = self.get_object()
        assignee_id = request.data.get('assignee_id')

        if assignee_id:
            from apps.accounts.models import User
            try:
                assignee = User.objects.get(pk=assignee_id, is_active=True)
            except User.DoesNotExist:
                return Response({'success': False, 'message': 'User not found.'}, status=404)
            old_assignee = issue.assignee
            issue.assignee = assignee
            issue.save()
            from apps.activity.signals import log_activity
            log_activity(issue, request.user, 'assigned',
                         old_value=str(old_assignee) if old_assignee else None,
                         new_value=str(assignee))
        else:
            issue.assignee = None
            issue.save()

        return Response({
            'success': True,
            'message': 'Issue assigned.',
            'data': IssueDetailSerializer(issue, context={'request': request}).data
        })

    @action(detail=True, methods=['post'], url_path='change-status')
    def change_status(self, request, pk=None):
        """POST /api/issues/{id}/change-status/"""
        issue = self.get_object()
        new_status = request.data.get('status')

        if new_status not in Issue.Status.values:
            return Response({
                'success': False,
                'message': f"Invalid status. Valid values: {', '.join(Issue.Status.values)}"
            }, status=400)

        old_status = issue.status
        issue.status = new_status

        if new_status == Issue.Status.RESOLVED and not issue.resolved_at:
            issue.resolved_at = timezone.now()
        elif new_status == Issue.Status.CLOSED:
            issue.closed_at = timezone.now()
        elif new_status in [Issue.Status.OPEN, Issue.Status.REOPENED]:
            issue.resolved_at = None
            issue.closed_at = None

        issue.save()

        from apps.activity.signals import log_activity
        log_activity(issue, request.user, 'status_changed',
                     old_value=old_status, new_value=new_status)

        logger.info(f"Issue #{issue.pk} status: {old_status} → {new_status} by {request.user.email}")

        return Response({
            'success': True,
            'message': f'Status changed to {issue.get_status_display()}.',
            'data': IssueDetailSerializer(issue, context={'request': request}).data
        })

    @action(detail=True, methods=['post'], url_path='change-priority')
    def change_priority(self, request, pk=None):
        """POST /api/issues/{id}/change-priority/"""
        issue = self.get_object()
        new_priority = request.data.get('priority')

        if new_priority not in Issue.Priority.values:
            return Response({
                'success': False,
                'message': f"Invalid priority. Valid: {', '.join(Issue.Priority.values)}"
            }, status=400)

        old_priority = issue.priority
        issue.priority = new_priority
        issue.save()

        from apps.activity.signals import log_activity
        log_activity(issue, request.user, 'priority_changed',
                     old_value=old_priority, new_value=new_priority)

        return Response({
            'success': True,
            'message': f'Priority changed to {issue.get_priority_display()}.',
            'data': IssueDetailSerializer(issue, context={'request': request}).data
        })

    @action(detail=True, methods=['post'], url_path='convert-to-kb')
    def convert_to_kb(self, request, pk=None):
        """
        POST /api/issues/{id}/convert-to-kb/
        Generates a pre-populated KB article from a resolved issue.
        """
        issue = self.get_object()

        if issue.status not in [Issue.Status.RESOLVED, Issue.Status.CLOSED]:
            return Response({
                'success': False,
                'message': 'Only resolved or closed issues can be converted to KB articles.'
            }, status=400)

        # Build a sensible pre-populated article body
        body = f"""## Problem

{issue.description}

## Root Cause

*[Describe the root cause identified during investigation]*

## Solution

*[Describe the solution applied]*

## Troubleshooting Steps

1. *[Step 1]*
2. *[Step 2]*
3. *[Step 3]*

## Related Information

- Original Issue: #{issue.pk}
- Priority: {issue.get_priority_display()}
- Resolved by: {issue.assignee.full_name if issue.assignee else 'Unknown'}
- Resolution time: {issue.resolution_time_hours} hours
"""

        return Response({
            'success': True,
            'message': 'KB article template generated. Edit and publish.',
            'data': {
                'suggested_title': f"How to resolve: {issue.title}",
                'body': body,
                'category_id': issue.category_id,
                'tag_ids': list(issue.tags.values_list('id', flat=True)),
                'source_issue_id': issue.pk,
            }
        })

    @action(detail=True, methods=['get'], url_path='timeline')
    def timeline(self, request, pk=None):
        """GET /api/issues/{id}/timeline/"""
        issue = self.get_object()
        from apps.activity.models import ActivityLog
        from apps.activity.serializers import ActivityLogSerializer
        logs = ActivityLog.objects.filter(issue=issue).select_related('user').order_by('created_at')
        return Response({
            'success': True,
            'data': ActivityLogSerializer(logs, many=True, context={'request': request}).data
        })

    @action(detail=False, methods=['get'], url_path='my-issues')
    def my_issues(self, request):
        """GET /api/issues/my-issues/ — Issues assigned to the current user."""
        qs = self.get_queryset().filter(assignee=request.user)
        qs = self.filter_queryset(qs)
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(IssueListSerializer(page, many=True, context={'request': request}).data)
        return Response({'success': True, 'data': IssueListSerializer(qs, many=True, context={'request': request}).data})

    @action(detail=False, methods=['get'], url_path='overdue')
    def overdue(self, request):
        """GET /api/issues/overdue/"""
        from django.utils import timezone
        qs = self.get_queryset().filter(
            due_date__lt=timezone.now()
        ).exclude(status__in=[Issue.Status.RESOLVED, Issue.Status.CLOSED])
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(IssueListSerializer(page, many=True, context={'request': request}).data)
        return Response({'success': True, 'data': IssueListSerializer(qs, many=True, context={'request': request}).data})


class CommentViewSet(viewsets.ModelViewSet):
    """CRUD for issue comments."""
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['issue', 'is_internal']
    ordering = ['created_at']

    def get_queryset(self):
        return Comment.objects.filter(is_deleted=False).select_related('author')

    def perform_create(self, serializer):
        comment = serializer.save(author=self.request.user)
        from apps.activity.signals import log_activity
        log_activity(comment.issue, self.request.user, 'comment_added', new_value=comment.body[:100])

    def destroy(self, request, *args, **kwargs):
        comment = self.get_object()
        if comment.author != request.user and request.user.role not in ['admin']:
            return Response({'success': False, 'message': 'Permission denied.'}, status=403)
        comment.is_deleted = True
        comment.save()
        return Response({'success': True, 'message': 'Comment deleted.'})


class AttachmentViewSet(viewsets.ModelViewSet):
    """File attachment upload/delete for issues."""
    serializer_class = AttachmentSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['issue']

    def get_queryset(self):
        return Attachment.objects.select_related('uploaded_by')

    def perform_create(self, serializer):
        uploaded_file = self.request.FILES.get('file')
        attachment = serializer.save(
            uploaded_by=self.request.user,
            file_name=uploaded_file.name if uploaded_file else 'unknown',
            file_size=uploaded_file.size if uploaded_file else 0,
            content_type=uploaded_file.content_type if uploaded_file else '',
        )
        from apps.activity.signals import log_activity
        log_activity(attachment.issue, self.request.user, 'attachment_added',
                     new_value=attachment.file_name)
