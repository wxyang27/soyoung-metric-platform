# Tech Stack Proposal

## MVP Recommendation

| Layer | Recommendation | Reason |
| --- | --- | --- |
| Backend | FastAPI | Lightweight, Python-friendly, easy to integrate with metadata scripts |
| Storage | SQLite for local MVP, PostgreSQL for shared deployment | Start simple, keep schema portable |
| Frontend | React + Vite + TypeScript | Fast iteration and good component ecosystem |
| Metadata | JSON seeds first, database later | Easy to diff, review, and bootstrap |
| Ingestion | Python + lark-cli | Matches current Feishu access path |
| Validation | JSON Schema | Stable contract for generated metadata |
| AI integration | HTTP API + local JSON export | Supports `soyoung_data_assistant` and future agents |

## Backend Modules

```text
backend/app/api       HTTP routes
backend/app/core      config, database, logging
backend/app/models    domain models and schemas
backend/app/services  search, lineage, SQL rendering, ingestion loading
```

## Frontend Modules

```text
frontend/src/pages       metric search, detail, data source map, dashboard governance
frontend/src/components  reusable table, filters, code preview, badges
frontend/src/services    API clients
frontend/src/styles      design tokens and global styles
```

## Design Principles

- Metadata first, computation second.
- Certified core tables before full warehouse coverage.
- Standard metric ID is the primary governance key.
- SQL templates should be readable and reviewable by data warehouse engineers.
- Dashboard metrics must either map to a standard metric or become a new metric proposal.

