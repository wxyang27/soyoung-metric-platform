"""Sync Feishu sheet ranges into local JSON files.

This script is a proof of concept for metadata ingestion. It relies on
`lark-cli` and the user's Feishu authorization.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]


def lark_cli_command() -> list[str]:
    """Return a command prefix that can invoke lark-cli on Windows and Unix."""
    appdata = os.environ.get("APPDATA")
    if appdata:
        npm_dir = Path(appdata) / "npm"
        run_js = npm_dir / "node_modules" / "@larksuite" / "cli" / "scripts" / "run.js"
        if run_js.exists():
            local_node = npm_dir / "node.exe"
            node = str(local_node) if local_node.exists() else shutil.which("node") or "node"
            return [node, str(run_js)]
    return ["lark-cli"]


def run_lark_read(spreadsheet_token: str, sheet_id: str, cell_range: str) -> dict[str, Any]:
    cmd = [
        *lark_cli_command(),
        "sheets",
        "+read",
        "--spreadsheet-token",
        spreadsheet_token,
        "--sheet-id",
        sheet_id,
        "--range",
        cell_range,
        "--as",
        "user",
    ]
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stdout)
    return json.loads(proc.stdout)


def normalize_rows(values: list[list[Any]]) -> list[dict[str, Any]]:
    if not values:
        return []

    header = [str(cell).strip() if cell is not None else "" for cell in values[0]]
    rows: list[dict[str, Any]] = []
    for raw_row in values[1:]:
        if not any(cell not in (None, "") for cell in raw_row):
            continue
        item: dict[str, Any] = {}
        for idx, key in enumerate(header):
            if not key:
                continue
            item[key] = raw_row[idx] if idx < len(raw_row) else None
        rows.append(item)
    return rows


def sync_source(config: dict[str, Any], only: str | None = None) -> None:
    for source_name, source in config.items():
        spreadsheet_token = source["spreadsheet_token"]
        for sheet_name, sheet in source["sheets"].items():
            job_name = f"{source_name}.{sheet_name}"
            if only and only != job_name:
                continue

            print(f"Syncing {job_name}...")
            payload = run_lark_read(
                spreadsheet_token=spreadsheet_token,
                sheet_id=sheet["sheet_id"],
                cell_range=sheet["range"],
            )
            values = payload["data"]["valueRange"].get("values", [])
            rows = normalize_rows(values)

            output_path = ROOT / sheet["output"]
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(
                json.dumps(rows, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            print(f"Wrote {len(rows)} rows -> {output_path.relative_to(ROOT)}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        default="ingestion/feishu/sources.example.json",
        help="Path to Feishu source config.",
    )
    parser.add_argument(
        "--only",
        help="Optional job name, e.g. metric_dictionary.derived_metrics.",
    )
    args = parser.parse_args()

    config_path = ROOT / args.config
    config = json.loads(config_path.read_text(encoding="utf-8"))
    sync_source(config, only=args.only)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
