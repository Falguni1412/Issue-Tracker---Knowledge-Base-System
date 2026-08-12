from rest_framework import serializers
from apps.accounts.serializers import UserBriefSerializer
from .models import Issue, Comment, Attachment, Category, Tag


class CategorySerializer(serializers.ModelSerializer):
    issue_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'color', 'icon', 'issue_count', 'created_at']
        read_only_fields = ['id', 'slug', 'created_at']

    def get_issue_count(self, obj):
        return obj.issues.filter(is_deleted=False).count()


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'color']
        read_only_fields = ['id', 'slug']


class AttachmentSerializer(serializers.ModelSerializer):
    uploaded_by = UserBriefSerializer(read_only=True)
    file_size_display = serializers.ReadOnlyField()

    class Meta:
        model = Attachment
        fields = ['id', 'file', 'file_name', 'file_size', 'file_size_display',
                  'content_type', 'uploaded_by', 'created_at']
        read_only_fields = ['id', 'file_name', 'file_size', 'content_type', 'created_at']


class CommentSerializer(serializers.ModelSerializer):
    author = UserBriefSerializer(read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'issue', 'author', 'body', 'is_internal', 'parent',
                  'replies', 'created_at', 'updated_at']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']

    def get_replies(self, obj):
        if obj.parent is None:
            replies = obj.replies.filter(is_deleted=False)
            return CommentSerializer(replies, many=True, context=self.context).data
        return []


class IssueListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views."""
    reporter = UserBriefSerializer(read_only=True)
    assignee = UserBriefSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    is_overdue = serializers.ReadOnlyField()
    comment_count = serializers.SerializerMethodField()

    class Meta:
        model = Issue
        fields = [
            'id', 'title', 'status', 'priority', 'category', 'reporter',
            'assignee', 'tags', 'due_date', 'is_overdue', 'comment_count',
            'created_at', 'updated_at', 'resolved_at',
        ]

    def get_comment_count(self, obj):
        return obj.comments.filter(is_deleted=False).count()


class IssueDetailSerializer(serializers.ModelSerializer):
    """Full serializer for detail view, including comments and attachments."""
    reporter = UserBriefSerializer(read_only=True)
    assignee = UserBriefSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments = serializers.SerializerMethodField()
    attachments = AttachmentSerializer(many=True, read_only=True)
    is_overdue = serializers.ReadOnlyField()
    resolution_time_hours = serializers.ReadOnlyField()

    # Write fields
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source='category', write_only=True, required=False, allow_null=True
    )
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=__import__('apps.accounts.models', fromlist=['User']).User.objects.filter(is_active=True),
        source='assignee', write_only=True, required=False, allow_null=True
    )
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, source='tags', write_only=True, required=False
    )

    class Meta:
        model = Issue
        fields = [
            'id', 'title', 'description', 'status', 'priority',
            'category', 'category_id',
            'reporter', 'assignee', 'assignee_id',
            'tags', 'tag_ids',
            'due_date', 'is_overdue', 'resolution_time_hours',
            'resolved_at', 'closed_at',
            'comments', 'attachments',
            'solution_article',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'reporter', 'resolved_at', 'closed_at', 'created_at', 'updated_at']

    def get_comments(self, obj):
        # Only top-level comments (replies are nested)
        comments = obj.comments.filter(is_deleted=False, parent=None)
        return CommentSerializer(comments, many=True, context=self.context).data

    def create(self, validated_data):
        tags = validated_data.pop('tags', [])
        issue = Issue.objects.create(**validated_data)
        issue.tags.set(tags)
        return issue

    def update(self, instance, validated_data):
        tags = validated_data.pop('tags', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if tags is not None:
            instance.tags.set(tags)
        return instance


class IssueCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating issues."""
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source='category', required=False, allow_null=True
    )
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=__import__('apps.accounts.models', fromlist=['User']).User.objects.filter(is_active=True),
        source='assignee', required=False, allow_null=True
    )
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, source='tags', required=False
    )

    class Meta:
        model = Issue
        fields = ['title', 'description', 'priority', 'category_id', 'assignee_id', 'tag_ids', 'due_date']

    def create(self, validated_data):
        tags = validated_data.pop('tags', [])
        issue = Issue.objects.create(**validated_data)
        issue.tags.set(tags)
        return issue
