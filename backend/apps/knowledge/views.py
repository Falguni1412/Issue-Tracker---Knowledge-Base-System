import logging
from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
import django_filters

from .models import Article, ArticleFeedback
from .serializers import ArticleListSerializer, ArticleDetailSerializer

logger = logging.getLogger('apps.knowledge')


class ArticleFilter(django_filters.FilterSet):
    category = django_filters.NumberFilter(field_name='category__id')
    tag = django_filters.CharFilter(field_name='tags__slug', lookup_expr='iexact')
    author = django_filters.NumberFilter(field_name='author__id')
    status = django_filters.MultipleChoiceFilter(choices=Article.Status.choices)

    class Meta:
        model = Article
        fields = ['status', 'category', 'tag', 'author']


class ArticleViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for KB articles.
    Custom actions: publish, archive, feedback, popular, recent, suggest.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ArticleFilter
    search_fields = ['title', 'body', 'summary', 'tags__name']
    ordering_fields = ['view_count', 'created_at', 'updated_at', 'helpful_count', 'reading_time']
    ordering = ['-updated_at']

    def get_queryset(self):
        qs = (
            Article.objects
            .select_related('author', 'category')
            .prefetch_related('tags', 'related_articles')
        )
        if self.action == 'list':
            user = self.request.user
            if user.role not in ['admin', 'developer', 'support']:
                qs = qs.filter(status=Article.Status.PUBLISHED)
        return qs

    def get_serializer_class(self):
        if self.action == 'list':
            return ArticleListSerializer
        return ArticleDetailSerializer

    def perform_create(self, serializer):
        article = serializer.save(author=self.request.user)
        logger.info(f"KB article #{article.pk} created by {self.request.user.email}: {article.title}")

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        Article.objects.filter(pk=instance.pk).update(view_count=instance.view_count + 1)
        instance.view_count += 1
        serializer = self.get_serializer(instance)
        return Response({'success': True, 'data': serializer.data})

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response({'success': True, 'data': serializer.data})

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response({'success': True, 'data': serializer.data}, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'success': True, 'data': serializer.data})

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        article = self.get_object()
        article.status = Article.Status.PUBLISHED
        article.published_at = timezone.now()
        article.save()
        logger.info(f"KB article #{article.pk} published by {request.user.email}")
        return Response({'success': True, 'message': 'Article published successfully.'})

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        article = self.get_object()
        article.status = Article.Status.ARCHIVED
        article.save()
        return Response({'success': True, 'message': 'Article archived.'})

    @action(detail=True, methods=['post'])
    def feedback(self, request, pk=None):
        article = self.get_object()
        vote = request.data.get('vote')
        if vote not in [ArticleFeedback.Vote.HELPFUL, ArticleFeedback.Vote.NOT_HELPFUL]:
            return Response({'success': False, 'message': 'Invalid vote. Use "helpful" or "not_helpful".'}, status=400)

        existing = ArticleFeedback.objects.filter(article=article, user=request.user).first()
        if existing:
            if existing.vote == vote:
                return Response({'success': True, 'message': 'Vote already recorded.'})
            # Swap vote counts
            if vote == ArticleFeedback.Vote.HELPFUL:
                Article.objects.filter(pk=article.pk).update(
                    helpful_count=article.helpful_count + 1,
                    not_helpful_count=max(0, article.not_helpful_count - 1)
                )
            else:
                Article.objects.filter(pk=article.pk).update(
                    not_helpful_count=article.not_helpful_count + 1,
                    helpful_count=max(0, article.helpful_count - 1)
                )
            existing.vote = vote
            existing.save()
        else:
            ArticleFeedback.objects.create(article=article, user=request.user, vote=vote)
            if vote == ArticleFeedback.Vote.HELPFUL:
                Article.objects.filter(pk=article.pk).update(helpful_count=article.helpful_count + 1)
            else:
                Article.objects.filter(pk=article.pk).update(not_helpful_count=article.not_helpful_count + 1)

        article.refresh_from_db()
        return Response({
            'success': True,
            'message': 'Feedback recorded.',
            'data': {
                'helpful_count': article.helpful_count,
                'not_helpful_count': article.not_helpful_count,
                'helpfulness_ratio': article.helpfulness_ratio,
                'user_vote': vote,
            }
        })

    @action(detail=False, methods=['get'])
    def popular(self, request):
        articles = Article.objects.filter(
            status=Article.Status.PUBLISHED
        ).order_by('-view_count')[:10]
        return Response({
            'success': True,
            'data': ArticleListSerializer(articles, many=True, context={'request': request}).data
        })

    @action(detail=False, methods=['get'])
    def recent(self, request):
        articles = Article.objects.filter(
            status=Article.Status.PUBLISHED
        ).order_by('-updated_at')[:10]
        return Response({
            'success': True,
            'data': ArticleListSerializer(articles, many=True, context={'request': request}).data
        })

    @action(detail=False, methods=['get'])
    def suggest(self, request):
        """
        GET /api/kb/articles/suggest/?q=<query>
        Live KB suggestions while user types a new issue title/description.
        """
        query = request.query_params.get('q', '').strip()
        if len(query) < 3:
            return Response({'success': True, 'data': []})

        articles = (
            Article.objects
            .filter(status=Article.Status.PUBLISHED)
            .filter(
                Q(title__icontains=query) |
                Q(summary__icontains=query) |
                Q(tags__name__icontains=query)
            )
            .distinct()
            .order_by('-view_count')[:5]
        )
        return Response({
            'success': True,
            'data': ArticleListSerializer(articles, many=True, context={'request': request}).data
        })
