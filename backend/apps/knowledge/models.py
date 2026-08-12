from django.db import models
from apps.accounts.models import User
from apps.issues.models import Category, Tag


class Article(models.Model):
    """
    Knowledge Base article — can be authored from scratch or converted from a resolved issue.
    """
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'
        ARCHIVED = 'archived', 'Archived'

    title = models.CharField(max_length=500)
    body = models.TextField(help_text='Markdown content')
    summary = models.TextField(blank=True, help_text='Short summary / excerpt')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='kb_articles', db_index=True)
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                related_name='kb_articles', db_index=True)
    tags = models.ManyToManyField(Tag, blank=True, related_name='kb_articles')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True)

    # Metrics
    view_count = models.PositiveIntegerField(default=0)
    helpful_count = models.PositiveIntegerField(default=0)
    not_helpful_count = models.PositiveIntegerField(default=0)
    reading_time = models.PositiveSmallIntegerField(default=1, help_text='Estimated reading time in minutes')

    # Source issue (when converted from resolved ticket)
    source_issue = models.ForeignKey(
        'issues.Issue', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='derived_articles'
    )

    # Related articles
    related_articles = models.ManyToManyField('self', blank=True, symmetrical=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'kb_articles'
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['status', 'category']),
            models.Index(fields=['view_count']),
            models.Index(fields=['published_at']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        # Auto-compute reading time (~200 words/min)
        word_count = len(self.body.split())
        self.reading_time = max(1, round(word_count / 200))
        # Auto-generate summary if empty
        if not self.summary and self.body:
            self.summary = ' '.join(self.body.split()[:40]) + '...'
        super().save(*args, **kwargs)

    @property
    def helpfulness_ratio(self):
        total = self.helpful_count + self.not_helpful_count
        if total == 0:
            return None
        return round((self.helpful_count / total) * 100, 1)


class ArticleFeedback(models.Model):
    """Tracks helpful/not-helpful votes per user per article."""
    class Vote(models.TextChoices):
        HELPFUL = 'helpful', 'Helpful'
        NOT_HELPFUL = 'not_helpful', 'Not Helpful'

    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='feedback')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    vote = models.CharField(max_length=15, choices=Vote.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'kb_article_feedback'
        unique_together = [['article', 'user']]

    def __str__(self):
        return f"{self.user} voted {self.vote} on '{self.article}'"
