from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import IssueViewSet, CommentViewSet, AttachmentViewSet, CategoryViewSet, TagViewSet

router = DefaultRouter()
router.register('categories', CategoryViewSet, basename='categories')
router.register('tags', TagViewSet, basename='tags')
router.register('comments', CommentViewSet, basename='comments')
router.register('attachments', AttachmentViewSet, basename='attachments')
router.register('', IssueViewSet, basename='issues')

urlpatterns = [
    path('', include(router.urls)),
]
