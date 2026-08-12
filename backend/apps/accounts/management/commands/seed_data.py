import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.accounts.models import User, Role
from apps.issues.models import Category, Tag, Issue, Comment
from apps.knowledge.models import Article, ArticleFeedback
from apps.activity.models import ActivityLog


class Command(BaseCommand):
    help = 'Seeds database with realistic SaaS data using Indian team names and Falguni branding.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting database seeding with Indian team names...'))

        # Clear old demo data if needed to avoid conflicts
        Issue.objects.all().delete()
        Article.objects.all().delete()
        User.objects.all().delete()

        # 1. Create Users with Indian Names & Falguni
        users_data = [
            {'email': 'falguni@nexus.io', 'username': 'falguni', 'first_name': 'Falguni', 'last_name': 'Patel', 'role': Role.ADMIN, 'department': 'Lead Systems Architect & UI Designer'},
            {'email': 'aarav@nexus.io', 'username': 'aarav', 'first_name': 'Aarav', 'last_name': 'Sharma', 'role': Role.DEVELOPER, 'department': 'Backend Engineering'},
            {'email': 'priya@nexus.io', 'username': 'priya', 'first_name': 'Priya', 'last_name': 'Verma', 'role': Role.DEVELOPER, 'department': 'Frontend Web Team'},
            {'email': 'rohan@nexus.io', 'username': 'rohan', 'first_name': 'Rohan', 'last_name': 'Gupta', 'role': Role.SUPPORT, 'department': 'Customer Support Tier 2'},
            {'email': 'ananya@nexus.io', 'username': 'ananya', 'first_name': 'Ananya', 'last_name': 'Iyer', 'role': Role.SUPPORT, 'department': 'Customer Support Tier 1'},
            {'email': 'vikram@nexus.io', 'username': 'vikram', 'first_name': 'Vikram', 'last_name': 'Malhotra', 'role': Role.VIEWER, 'department': 'Product QA'},
        ]

        created_users = []
        for ud in users_data:
            user = User.objects.create(
                email=ud['email'],
                username=ud['username'],
                first_name=ud['first_name'],
                last_name=ud['last_name'],
                role=ud['role'],
                department=ud['department'],
                is_staff=ud['role'] == Role.ADMIN,
                is_superuser=ud['role'] == Role.ADMIN,
            )
            user.set_password('Password123!')
            user.save()
            self.stdout.write(f"Created user: {user.full_name} ({user.email})")
            created_users.append(user)

        falguni_admin = created_users[0]
        aarav_dev = created_users[1]
        priya_dev = created_users[2]
        rohan_support = created_users[3]
        ananya_support = created_users[4]
        vikram_qa = created_users[5]

        # 2. Categories
        categories_data = [
            {'name': 'Database & Storage', 'color': '#ef4444', 'icon': 'database', 'description': 'MySQL connection pools, ORM query locks, and storage issues'},
            {'name': 'Authentication & Security', 'color': '#8b5cf6', 'icon': 'shield-check', 'description': 'JWT tokens, OAuth2 integration, and session timeouts'},
            {'name': 'API Gateway & Network', 'color': '#3b82f6', 'icon': 'network', 'description': 'REST endpoint throttling, 502 Bad Gateway, CORS policies'},
            {'name': 'Frontend UI/UX', 'color': '#10b981', 'icon': 'layout', 'description': 'Browser rendering bugs, dark mode toggles, state sync'},
            {'name': 'DevOps & Deployment', 'color': '#f59e0b', 'icon': 'server', 'description': 'CI/CD pipeline failures, Docker containers, SSL certs'},
        ]

        created_categories = []
        for cd in categories_data:
            cat, _ = Category.objects.get_or_create(name=cd['name'], defaults=cd)
            created_categories.append(cat)

        # 3. Tags
        tags_data = [
            {'name': 'MySQL', 'color': '#ef4444'},
            {'name': 'JWT', 'color': '#8b5cf6'},
            {'name': 'Timeout', 'color': '#f59e0b'},
            {'name': 'Performance', 'color': '#10b981'},
            {'name': 'High Priority', 'color': '#dc2626'},
            {'name': 'Docker', 'color': '#0284c7'},
            {'name': 'Security', 'color': '#4c1d95'},
            {'name': 'Regression', 'color': '#b45309'},
        ]

        created_tags = []
        for td in tags_data:
            tag, _ = Tag.objects.get_or_create(name=td['name'], defaults=td)
            created_tags.append(tag)

        # 4. Knowledge Articles authored by Falguni and team
        articles_data = [
            {
                'title': 'Database Connection Timeout Resolution Guide',
                'summary': 'Step-by-step resolution for MySQL pool exhaustion and connection timeouts in production environment.',
                'body': """## Problem Description
Applications experience intermittent `OperationalError: (2006, 'MySQL server has gone away')` or connection timeout errors under heavy traffic peak hours.

## Root Cause
1. MySQL `max_connections` parameter is set too low (default 151).
2. Django DB connection age is set to 0, forcing a fresh handshake for every HTTP request.
3. Connection leak in asynchronous background tasks.

## Step-by-Step Resolution

### Step 1: Adjust MySQL Configuration
Edit your `/etc/mysql/my.cnf` or `my.ini`:
```ini
[mysqld]
max_connections = 500
wait_timeout = 600
interactive_timeout = 600
max_allowed_packet = 64M
```

### Step 2: Configure Django Connection Pooling
In your `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'issue_tracker_kb',
        'CONN_MAX_AGE': 300,  # Reuse connections for up to 5 minutes
    }
}
```

### Step 3: Verify Connection State
Run the following MySQL query to monitor live active connections:
```sql
SHOW GLOBAL STATUS LIKE 'Threads_connected';
SHOW FULL PROCESSLIST;
```

## Verification
Deploy the updated configuration and monitor APM response metrics. Total active connection pool should stay below 60% capacity.""",
                'category': created_categories[0],
                'author': falguni_admin,
                'status': Article.Status.PUBLISHED,
                'view_count': 185,
                'helpful_count': 42,
                'not_helpful_count': 1,
            },
            {
                'title': 'JWT Authentication & Token Expiry Troubleshooting',
                'summary': 'How to handle 401 Unauthorized errors and setup automatic JWT refresh handling on client applications.',
                'body': """## Overview
JSON Web Tokens (JWT) are used for stateless API authorization. When access tokens expire, clients must seamlessly obtain a new token using their refresh token.

## Common Symptoms
- Users randomly logged out while actively filling forms
- API endpoints returning `401 Unauthorized` with `{"code": "token_not_valid"}`

## Solution Implementation

### Frontend Axios Interceptor Example
```javascript
axios.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const refreshToken = localStorage.getItem('refresh_token');
      const { data } = await axios.post('/api/auth/refresh/', { refresh: refreshToken });
      localStorage.setItem('access_token', data.access);
      axios.defaults.headers.common['Authorization'] = `Bearer ${data.access}`;
      return axios(originalRequest);
    }
    return Promise.reject(error);
  }
);
```""",
                'category': created_categories[1],
                'author': aarav_dev,
                'status': Article.Status.PUBLISHED,
                'view_count': 120,
                'helpful_count': 31,
                'not_helpful_count': 2,
            },
            {
                'title': 'CORS Configuration & Preflight 403 Forbidden Troubleshooting',
                'summary': 'Resolving Cross-Origin Resource Sharing errors between SPA frontend and Django REST Framework API backend.',
                'body': """## Issue Summary
Web browsers block cross-origin HTTP requests when OPTIONS preflight responses do not include appropriate headers.

## Fix Instructions
Ensure `django-cors-headers` is installed and placed before `CommonMiddleware`:

```python
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    ...
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:8080",
    "http://127.0.0.1:8000",
]
CORS_ALLOW_CREDENTIALS = True
```""",
                'category': created_categories[2],
                'author': priya_dev,
                'status': Article.Status.PUBLISHED,
                'view_count': 94,
                'helpful_count': 22,
                'not_helpful_count': 0,
            }
        ]

        created_articles = []
        for ad in articles_data:
            art = Article.objects.create(**ad)
            art.tags.add(created_tags[0], created_tags[1], created_tags[3])
            created_articles.append(art)

        # 5. Create Realistic Issues with Indian names
        now = timezone.now()
        issues_data = [
            {
                'title': 'Database connection timeout during peak morning load in Mumbai region',
                'description': 'The backend API fails with 500 error when reporting metrics at 09:00 AM. Log shows connection pool exhausted.',
                'status': Issue.Status.OPEN,
                'priority': Issue.Priority.CRITICAL,
                'category': created_categories[0],
                'reporter': rohan_support,
                'assignee': falguni_admin,
                'due_date': now + timedelta(hours=4),
            },
            {
                'title': 'JWT token refresh endpoint returns 400 Bad Request intermittently',
                'description': 'Users complain about being abruptly logged out. The token refresh payload is missing required grant fields.',
                'status': Issue.Status.IN_PROGRESS,
                'priority': Issue.Priority.HIGH,
                'category': created_categories[1],
                'reporter': ananya_support,
                'assignee': aarav_dev,
                'due_date': now + timedelta(days=1),
            },
            {
                'title': 'CORS preflight request failing for local SPA dev port 8080',
                'description': 'Frontend developer unable to test local build against staging API because CORS header missing.',
                'status': Issue.Status.RESOLVED,
                'priority': Issue.Priority.MEDIUM,
                'category': created_categories[2],
                'reporter': priya_dev,
                'assignee': falguni_admin,
                'due_date': now - timedelta(days=1),
                'resolved_at': now - timedelta(hours=2),
                'solution_article': created_articles[2],
            },
            {
                'title': 'Dark mode theme state resets on browser tab refresh',
                'description': 'Selecting dark mode in settings works until browser page is reloaded.',
                'status': Issue.Status.OPEN,
                'priority': Issue.Priority.LOW,
                'category': created_categories[3],
                'reporter': vikram_qa,
                'assignee': priya_dev,
                'due_date': now + timedelta(days=3),
            },
            {
                'title': 'Docker container memory leak in background worker job',
                'description': 'Worker node RAM grows to 100% after processing 500 image upload attachments.',
                'status': Issue.Status.PENDING,
                'priority': Issue.Priority.CRITICAL,
                'category': created_categories[4],
                'reporter': falguni_admin,
                'assignee': aarav_dev,
                'due_date': now - timedelta(hours=12),
            },
        ]

        for idx, idata in enumerate(issues_data):
            issue = Issue.objects.create(**idata)
            issue.tags.add(created_tags[idx % len(created_tags)], created_tags[(idx + 1) % len(created_tags)])

            # Comments
            Comment.objects.create(
                issue=issue,
                author=idata['reporter'],
                body="I have attached the initial server log trace from APM dashboard.",
            )
            if idata['assignee']:
                Comment.objects.create(
                    issue=issue,
                    author=idata['assignee'],
                    body=f"Investigating the root cause. Checking database connection limits and pool configuration.",
                )

            # Activity Logs
            ActivityLog.objects.create(
                issue=issue,
                user=idata['reporter'],
                action=ActivityLog.Action.CREATED,
                new_value=f"Created issue: {issue.title}"
            )
            if idata['assignee']:
                ActivityLog.objects.create(
                    issue=issue,
                    user=idata['reporter'],
                    action=ActivityLog.Action.ASSIGNED,
                    new_value=str(idata['assignee'])
                )
            if idata['status'] == Issue.Status.RESOLVED:
                ActivityLog.objects.create(
                    issue=issue,
                    user=idata['assignee'],
                    action=ActivityLog.Action.RESOLVED,
                    old_value='in_progress',
                    new_value='resolved'
                )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with Indian team names (Lead: Falguni)!'))
