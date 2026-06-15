# Feishu Ingestion

This folder contains the first metadata ingestion proof of concept.

## Inputs

- Metric dictionary spreadsheet: `AxgVsItPmhqjwatTKjLctxeAnsp`
- Warehouse table catalog spreadsheet: `MiTlsDRK1hOehRt1XWRc49zanuf`

The source configuration is stored in `sources.example.json`.

## Prerequisites

1. Install `lark-cli`.
2. Complete Feishu user authorization for sheet read scopes:
   - `sheets:spreadsheet.meta:read`
   - `sheets:spreadsheet:read`

## Usage

Sync all configured ranges:

```bash
python ingestion/feishu/sync_feishu_sheets.py
```

Sync one job:

```bash
python ingestion/feishu/sync_feishu_sheets.py --only metric_dictionary.derived_metrics
```

The script writes raw normalized JSON into `metadata/**`.

## Notes

The first milestone intentionally keeps ingestion simple. Later iterations can add schema validation, diff reports, and automatic lineage extraction from SQL.

