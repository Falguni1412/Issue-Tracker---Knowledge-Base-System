from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ArticleViewSet

router = DefaultRouter()
router.register('articles', ArticleViewSet, basename='kb-articles')

urlpatterns = [
    path('', include(router.urls)),
]
