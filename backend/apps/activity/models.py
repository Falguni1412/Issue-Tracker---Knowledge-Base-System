from django.db import models
from apps.accounts.models import User
from apps.issues.models import Issue


class ActivityLog(models.Model):
    """
    Immutable audit trail of every significant event on an issue.
    Written by Django signals — never directly by views.
    """
    class Action(models.TextChoices):
        CREATED = 'created', 'Issue Created'
        UPDATED = 'updated', 'Issue Updated'
        ASSIGNED = 'assigned', 'Assigned'
        STATUS_CHANGED = 'status_changed', 'Status Changed'
        PRIORITY_CHANGED = 'priority_changed', 'Priority Changed'
        COMMENT_ADDED = 'comment_added', 'Comment Added'
        ATTACHMENT_ADDED = 'attachment_added', 'Attachment Added'
        RESOLVED = 'resolved', 'Resolved'
        CLOSED = 'closed', 'Closed'
        REOPENED = 'reopened', 'Reopened'
        KB_LINKED = 'kb_linked', 'KB Article Linked'
        CONVERTED_TO_KB = 'converted_to_kb', 'Converted to KB Article'

    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='activity_logs', db_index=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='activity_logs')
    action = models.CharField(max_length=30, choices=Action.choices, db_index=True)
    old_value = models.TextField(blank=True, null=True)
    new_value = models.TextField(blank=True, null=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'activity_logs'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['issue', 'created_at']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['action']),
        ]

    def __str__(self):
        return f"{self.action} on Issue #{self.issue_id} by {self.user}"
