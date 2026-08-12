from rest_framework import serializers
from apps.accounts.serializers import UserBriefSerializer
from apps.issues.serializers import CategorySerializer, TagSerializer
from .models import Article, ArticleFeedback


class ArticleListSerializer(serializers.ModelSerializer):
    author = UserBriefSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    helpfulness_ratio = serializers.ReadOnlyField()

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'summary', 'status', 'category', 'author', 'tags',
            'view_count', 'helpful_count', 'not_helpful_count', 'helpfulness_ratio',
            'reading_time', 'created_at', 'updated_at', 'published_at',
        ]


class ArticleDetailSerializer(serializers.ModelSerializer):
    author = UserBriefSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    related_articles = ArticleListSerializer(many=True, read_only=True)
    helpfulness_ratio = serializers.ReadOnlyField()
    user_vote = serializers.SerializerMethodField()

    # Write fields
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=__import__('apps.issues.models', fromlist=['Category']).Category.objects.all(),
        source='category', write_only=True, required=False, allow_null=True
    )
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=__import__('apps.issues.models', fromlist=['Tag']).Tag.objects.all(),
        many=True, source='tags', write_only=True, required=False
    )
    related_article_ids = serializers.PrimaryKeyRelatedField(
        queryset=Article.objects.all(), many=True, source='related_articles',
        write_only=True, required=False
    )

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'body', 'summary', 'status',
            'category', 'category_id',
            'author',
            'tags', 'tag_ids',
            'related_articles', 'related_article_ids',
            'source_issue',
            'view_count', 'helpful_count', 'not_helpful_count', 'helpfulness_ratio',
            'reading_time', 'user_vote',
            'created_at', 'updated_at', 'published_at',
        ]
        read_only_fields = [
            'id', 'author', 'view_count', 'helpful_count', 'not_helpful_count',
            'reading_time', 'created_at', 'updated_at', 'published_at',
        ]

    def get_user_vote(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            feedback = obj.feedback.filter(user=request.user).first()
            return feedback.vote if feedback else None
        return None

    def create(self, validated_data):
        tags = validated_data.pop('tags', [])
        related = validated_data.pop('related_articles', [])
        article = Article.objects.create(**validated_data)
        article.tags.set(tags)
        article.related_articles.set(related)
        return article

    def update(self, instance, validated_data):
        tags = validated_data.pop('tags', None)
        related = validated_data.pop('related_articles', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if tags is not None:
            instance.tags.set(tags)
        if related is not None:
            instance.related_articles.set(related)
        return instance


class ArticleFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArticleFeedback
        fields = ['id', 'article', 'vote', 'created_at']
        read_only_fields = ['id', 'created_at']
