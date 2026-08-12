import logging
from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.issues.models import Issue, Category, Tag, Comment
from apps.knowledge.models import Article
from apps.accounts.models import User
from apps.issues.serializers import IssueListSerializer, CategorySerializer, TagSerializer
from apps.knowledge.serializers import ArticleListSerializer
from apps.accounts.serializers import UserBriefSerializer

logger = logging.getLogger('apps.search')


class GlobalSearchView(APIView):
    """
    GET /api/search/?q=<query>
    Universal global search across Issues, KB Articles, Users, Categories, Tags, and Comments.
    Returns results grouped by type.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query = request.query_params.get('q', '').strip()
        if not query or len(query) < 2:
            return Response({
                'success': True,
                'data': {
                    'query': query,
                    'issues': [],
                    'kb_articles': [],
                    'users': [],
                    'categories': [],
                    'tags': [],
                }
            })

        # 1. Search Issues
        issues = (
            Issue.objects
            .filter(is_deleted=False)
            .filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(id__iexact=query.lstrip('#'))
            )
            .select_related('reporter', 'assignee', 'category')
            .prefetch_related('tags')[:10]
        )

        # 2. Search KB Articles
        kb_articles = (
            Article.objects
            .filter(status=Article.Status.PUBLISHED)
            .filter(
                Q(title__icontains=query) |
                Q(summary__icontains=query) |
                Q(body__icontains=query)
            )
            .select_related('author', 'category')
            .prefetch_related('tags')[:10]
        )

        # 3. Search Users
        users = (
            User.objects
            .filter(is_active=True)
            .filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(email__icontains=query) |
                Q(username__icontains=query) |
                Q(department__icontains=query)
            )[:10]
        )

        # 4. Search Categories
        categories = Category.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )[:5]

        # 5. Search Tags
        tags = Tag.objects.filter(name__icontains=query)[:10]

        return Response({
            'success': True,
            'data': {
                'query': query,
                'issues': IssueListSerializer(issues, many=True, context={'request': request}).data,
                'kb_articles': ArticleListSerializer(kb_articles, many=True, context={'request': request}).data,
                'users': UserBriefSerializer(users, many=True, context={'request': request}).data,
                'categories': CategorySerializer(categories, many=True, context={'request': request}).data,
                'tags': TagSerializer(tags, many=True, context={'request': request}).data,
            }
        })
