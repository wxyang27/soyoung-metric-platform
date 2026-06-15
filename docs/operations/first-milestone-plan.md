# First Milestone Work Plan

## Objective

Build a usable metric governance MVP for the management center.

The first milestone focuses on:

1. Metadata ingestion from Feishu.
2. Metric and data source search.
3. Metric detail pages.
4. SQL template display and generation basics.
5. Dashboard metric mapping governance.

## Week 1: Foundation

- Finalize PRD and metadata model.
- Confirm Feishu source documents and sheet IDs.
- Implement raw Feishu sheet sync.
- Store raw metadata JSON files under `metadata/**`.
- Define data quality checks for required fields.

Deliverables:

- `docs/prd/metric-platform-prd.md`
- `docs/architecture/metadata-model.md`
- `ingestion/feishu/sync_feishu_sheets.py`
- Raw JSON output for metric dictionary and warehouse catalog.

## Week 2: Metadata Normalization

- Normalize atomic metrics, derived metrics, dimensions, data sources, and dashboard mappings.
- Add schema validation.
- Build first lineage extraction from SQL source table names.
- Mark certified core data sources.

Deliverables:

- Normalized metadata JSON.
- Validation report.
- Initial metric-to-table lineage.

## Week 3: Backend MVP

- Create FastAPI service.
- Add SQLite or PostgreSQL persistence.
- Implement APIs:
  - `GET /metrics`
  - `GET /metrics/{metric_id}`
  - `GET /data-sources`
  - `GET /dashboard-metrics`
  - `GET /lineage/metrics/{metric_id}`

Deliverables:

- Backend service with local metadata loading.
- Basic API tests.

## Week 4: Frontend MVP

- Create metric search page.
- Create metric detail page.
- Create data source detail page.
- Create dashboard mapping governance page.
- Add SQL template preview and copy button.

Deliverables:

- Local web app for internal review.

## Week 5-6: Governance Workflow

- Add dashboard metric matching workflow.
- Add owner, status, and version fields to UI.
- Add manual mapping and conflict marking.
- Add exportable governance progress report.

Deliverables:

- Dashboard metric governance loop.
- First review report for 288 dashboard metrics.

## Open Decisions

- Persistence: SQLite for local MVP or PostgreSQL from day one.
- Frontend stack: React + Vite is recommended.
- Deployment: local-only first, then internal server.
- Authentication: defer until MVP review unless sensitive data is exposed.

