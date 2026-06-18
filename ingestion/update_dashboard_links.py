"""Refresh dashboard metric links from the Feishu dashboard inventory sheet."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SPREADSHEET_TOKEN = "WQRbsbh0QhEfuPt6onHcGcHbnGh"
SHEET_ID = "aWVtIZ"
CELL_RANGE = f"{SHEET_ID}!A1:F500"
TARGET_FILES = [
    ROOT / "metadata" / "dashboards" / "dashboard_metrics.matched.json",
    ROOT / "metadata" / "dashboards" / "dashboard_metrics.normalized.json",
]


def lark_cli_command() -> list[str]:
    appdata = os.environ.get("APPDATA")
    if appdata:
        npm_dir = Path(appdata) / "npm"
        run_js = npm_dir / "node_modules" / "@larksuite" / "cli" / "scripts" / "run.js"
        if run_js.exists():
            local_node = npm_dir / "node.exe"
            node = str(local_node) if local_node.exists() else shutil.which("node") or "node"
            return [node, str(run_js)]
    return ["lark-cli"]


def run_lark_read() -> dict[str, Any]:
    cmd = [
        *lark_cli_command(),
        "sheets",
        "+read",
        "--spreadsheet-token",
        SPREADSHEET_TOKEN,
        "--sheet-id",
        SHEET_ID,
        "--range",
        CELL_RANGE,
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
    output = proc.stdout.strip()
    json_start = output.find("{")
    if json_start > 0:
        output = output[json_start:]
    return json.loads(output)


def cell_text(cell: Any) -> str:
    if cell in (None, ""):
        return ""
    if isinstance(cell, list) and cell and isinstance(cell[0], dict):
        return str(cell[0].get("text") or cell[0].get("link") or "")
    return str(cell).strip()


def cell_link(cell: Any) -> str:
    if isinstance(cell, list):
        for item in cell:
            if isinstance(item, dict) and item.get("link"):
                return str(item["link"]).strip()
    if isinstance(cell, dict) and cell.get("link"):
        return str(cell["link"]).strip()
    text = cell_text(cell)
    return text if text.startswith(("http://", "https://")) else ""


def normalize_key(*parts: str) -> tuple[str, ...]:
    return tuple(part.strip().lower() for part in parts)


def build_link_maps(values: list[list[Any]]) -> tuple[dict[tuple[str, str], str], dict[str, str]]:
    exact: dict[tuple[str, str], str] = {}
    by_dashboard: dict[str, str] = {}

    for row in values[1:]:
        if len(row) < 4:
            continue
        metric_name = cell_text(row[0])
        dashboard_name = cell_text(row[2])
        link = cell_link(row[3])
        if not dashboard_name or not link:
            continue
        by_dashboard.setdefault(dashboard_name.strip().lower(), link)
        if metric_name:
            exact[normalize_key(dashboard_name, metric_name)] = link

    return exact, by_dashboard


def update_file(path: Path, exact: dict[tuple[str, str], str], by_dashboard: dict[str, str]) -> tuple[int, int]:
    if not path.exists():
        return 0, 0

    rows = json.loads(path.read_text(encoding="utf-8"))
    changed = 0
    with_link = 0
    for row in rows:
        dashboard_name = str(row.get("dashboard_name") or "")
        metric_name = str(row.get("metric_name") or "")
        link = exact.get(normalize_key(dashboard_name, metric_name)) or by_dashboard.get(dashboard_name.strip().lower())
        if not link:
            continue
        with_link += 1
        if row.get("dashboard_url") != link:
            row["dashboard_url"] = link
            changed += 1

    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return changed, with_link


def main() -> int:
    payload = run_lark_read()
    values = payload["data"]["valueRange"].get("values", [])
    exact, by_dashboard = build_link_maps(values)

    for path in TARGET_FILES:
        changed, with_link = update_file(path, exact, by_dashboard)
        print(f"{path.relative_to(ROOT)}: updated {changed}, rows with links {with_link}")

    print(f"Loaded {len(exact)} metric-level links and {len(by_dashboard)} dashboard-level links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
