from django.contrib import admin
from .models import Article, ArticleFeedback


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'status', 'category', 'author', 'view_count', 'reading_time', 'updated_at']
    list_filter = ['status', 'category']
    search_fields = ['title', 'body', 'summary']
    readonly_fields = ['view_count', 'helpful_count', 'not_helpful_count', 'reading_time', 'created_at', 'updated_at']
    raw_id_fields = ['author', 'category', 'source_issue']
    date_hierarchy = 'created_at'


@admin.register(ArticleFeedback)
class ArticleFeedbackAdmin(admin.ModelAdmin):
    list_display = ['article', 'user', 'vote', 'created_at']
    list_filter = ['vote']
