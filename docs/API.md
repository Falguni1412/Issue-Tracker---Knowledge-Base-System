# API Endpoints Reference

All endpoints return a standardized JSON envelope:
```json
{
  "success": true,
  "data": { ... },
  "meta": { "count": 10, "page": 1, "total_pages": 1 },
  "message": "Optional response message"
}
```

## Authentication APIs
- `POST /api/auth/login/` — Authenticate user, returns access & refresh JWT tokens
- `POST /api/auth/refresh/` — Obtain new access token using refresh token
- `GET /api/auth/me/` — Retrieve current user profile
- `POST /api/auth/logout/` — Blacklist refresh token

## Issue Management APIs
- `GET /api/issues/` — List issues (Supports `status`, `priority`, `category`, `assignee`, `is_overdue`, `search`)
- `POST /api/issues/` — Create new issue
- `GET /api/issues/{id}/` — Retrieve issue details with comments & attachments
- `POST /api/issues/{id}/assign/` — Reassign issue
- `POST /api/issues/{id}/change-status/` — Update status
- `POST /api/issues/{id}/change-priority/` — Update priority
- `POST /api/issues/{id}/convert-to-kb/` — Generate KB article draft from resolved issue
- `GET /api/issues/{id}/timeline/` — Retrieve activity history audit log

## Knowledge Base APIs
- `GET /api/kb/articles/` — List published KB articles
- `POST /api/kb/articles/` — Publish new KB article
- `GET /api/kb/articles/suggest/?q=<query>` — Live search-before-you-solve suggestions
- `POST /api/kb/articles/{id}/feedback/` — Record helpful/not-helpful vote

## Dashboard & Search APIs
- `GET /api/dashboard/stats/` — Aggregated KPIs & 14-day resolution velocity
- `GET /api/dashboard/team-workload/` — Per-developer issue workload
- `GET /api/search/?q=<query>` — Universal search across issues, KB, users
