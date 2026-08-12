# Database & SQL Schema Optimization Guide

## Normalized MySQL Relational Schema

```
+----------------+       +-------------------+       +--------------------+
|     users      |       |      issues       |       |    kb_articles     |
+----------------+       +-------------------+       +--------------------+
| id (PK)        | <---| | id (PK)           | |---> | id (PK)            |
| email (UQ)     |       | title             | |     | title              |
| role           |       | description       | |     | body               |
| department     |       | status            | |     | summary            |
+----------------+       | priority          | |     | category_id (FK)   |
                         | assignee_id (FK)  | |     | author_id (FK)     |
                         | reporter_id (FK)  | |     | source_issue_id(FK)|
                         | category_id (FK)  | |     | view_count         |
                         | solution_art (FK) |-|-    | helpful_count      |
                         +-------------------+ |     +--------------------+
                                               |
                         +-------------------+ |
                         |   activity_logs   | |
                         +-------------------+ |
                         | id (PK)           | |
                         | issue_id (FK) ----|-+
                         | user_id (FK)      |
                         | action            |
                         | old_value         |
                         | new_value         |
                         +-------------------+
```

## SQL Query Optimizations & Indexing Strategy

1. **Compound Index on Issues**:
   - `INDEX(status, priority)` — Accelerates filtering for open critical tickets on dashboard.
   - `INDEX(assignee, status)` — Accelerates "Assigned to Me" query.
   - `INDEX(due_date)` — Enables instant range filtering for overdue ticket scans.

2. **Covering Query Aggregations**:
   - `DashboardStatsView` uses `Count('id', filter=Q(...))` in a single SQL query to fetch all 6 KPI cards simultaneously, eliminating N+1 DB roundtrips.

3. **Strict Table Charset**:
   - Uses `utf8mb4` with `utf8mb4_unicode_ci` collation to safely support code block emojis, stack traces, and multi-byte text.
