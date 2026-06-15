# Metadata

This folder stores versioned metadata seeds and schemas.

## Folders

- `metrics/`: atomic metrics, derived metrics, composite metrics, profile fields.
- `dimensions/`: standard business dimensions.
- `data_sources/`: core data source map and full warehouse table catalog.
- `dashboards/`: dashboard metric mappings and governance status.
- `lineage/`: metric-to-source and metric-to-dashboard lineage.

## File Naming

- `*.schema.json`: JSON Schema contracts.
- `*.raw.json`: raw normalized output from Feishu ingestion.
- `*.normalized.json`: reviewed metadata ready for backend loading.

