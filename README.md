# Soyoung Metric Platform

Metric governance platform for Soyoung management analytics.

This repository is the working space for the management-center metric platform. It covers metric assets, data source maps, metric lineage, SQL generation, dashboard mapping governance, and AI-assisted data Q&A.

## First Milestone

1. Stabilize the PRD and MVP scope.
2. Define metadata schemas for metrics, dimensions, data sources, dashboards, and lineage.
3. Build a Feishu ingestion proof of concept for metric dictionaries and data warehouse table catalogs.
4. Prepare the first backend and frontend MVP around metric search and metric detail pages.

## Directory Guide

```text
docs/                 PRD, architecture, research, and operation docs
metadata/             Versioned metadata seeds and JSON schemas
sql_templates/        Reusable SQL templates by business domain
ingestion/            Feishu and warehouse metadata sync scripts
backend/              API service, domain models, and backend tests
frontend/             Web application pages, components, and services
scripts/              Local utility scripts
tests/                Cross-module tests and fixtures
```

