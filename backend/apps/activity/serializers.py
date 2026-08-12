from rest_framework import serializers
from apps.accounts.serializers import UserBriefSerializer
from .models import ActivityLog


class ActivityLogSerializer(serializers.ModelSerializer):
    user = UserBriefSerializer(read_only=True)
    action_display = serializers.CharField(source='get_action_display', read_only=True)

    class Meta:
        model = ActivityLog
        fields = ['id', 'action', 'action_display', 'user', 'old_value', 'new_value', 'metadata', 'created_at']
