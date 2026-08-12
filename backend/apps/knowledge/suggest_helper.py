from django.db import models as django_models


# Fix the suggest method to use Q objects properly
def _suggest_fixed(self, request):
    from django.db.models import Q
    query = request.query_params.get('q', '').strip()
    if len(query) < 3:
        from rest_framework.response import Response
        return Response({'success': True, 'data': []})

    from .models import Article
    from .serializers import ArticleListSerializer
    from rest_framework.response import Response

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
    return Response({'success': True, 'data': ArticleListSerializer(articles, many=True, context={'request': request}).data})
