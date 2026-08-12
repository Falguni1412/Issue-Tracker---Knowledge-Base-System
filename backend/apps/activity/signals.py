"""
Activity logging helpers called from issue views.
These are plain functions (not Django signals) for simplicity and testability.
"""
import logging
from .models import ActivityLog

logger = logging.getLogger('apps.activity')


def log_activity(issue, user, action, old_value=None, new_value=None, metadata=None):
    """
    Create an ActivityLog entry. Swallows exceptions to never break the main request.
    """
    try:
        ActivityLog.objects.create(
            issue=issue,
            user=user,
            action=action,
            old_value=str(old_value) if old_value is not None else None,
            new_value=str(new_value) if new_value is not None else None,
            metadata=metadata or {},
        )
    except Exception as exc:
        logger.error(f"Failed to log activity for issue #{issue.pk}: {exc}", exc_info=True)


def log_issue_created(issue, user):
    log_activity(issue, user, ActivityLog.Action.CREATED,
                 new_value=f"Issue created: {issue.title}")


def log_issue_updated(old_instance, new_instance, user):
    """Log field-level changes when an issue is updated."""
    watched_fields = ['title', 'description', 'status', 'priority', 'assignee', 'category', 'due_date']
    for field in watched_fields:
        old_val = getattr(old_instance, field + '_id' if field in ['assignee', 'category'] else field, None)
        new_val = getattr(new_instance, field + '_id' if field in ['assignee', 'category'] else field, None)
        if str(old_val) != str(new_val):
            action = _field_to_action(field)
            log_activity(new_instance, user, action,
                         old_value=str(old_val), new_value=str(new_val))


def _field_to_action(field):
    mapping = {
        'status': ActivityLog.Action.STATUS_CHANGED,
        'priority': ActivityLog.Action.PRIORITY_CHANGED,
        'assignee': ActivityLog.Action.ASSIGNED,
    }
    return mapping.get(field, ActivityLog.Action.UPDATED)
