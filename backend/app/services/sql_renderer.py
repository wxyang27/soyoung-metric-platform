from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
TEMPLATE_DIR = ROOT / "sql_templates"


def render_sql(template_id: str, biz_date: str, dimensions: list[str], filters: list[str]) -> str:
    template_path = TEMPLATE_DIR / f"{template_id}.sql"
    if not template_path.exists():
        raise FileNotFoundError(f"SQL template not found: {template_id}")

    dimensions_sql = ",\n  ".join(dimensions) if dimensions else "'ALL' AS total_key"
    group_by_sql = ", ".join(dimensions) if dimensions else "total_key"
    filters_sql = ""
    if filters:
        filters_sql = "\n  AND " + "\n  AND ".join(filters)

    sql = template_path.read_text(encoding="utf-8")
    sql = sql.replace("${biz_date}", biz_date)
    sql = sql.replace("${dimensions}", dimensions_sql)
    sql = sql.replace("${filters}", filters_sql)
    sql = sql.replace("GROUP BY 'ALL' AS total_key", f"GROUP BY {group_by_sql}")
    return sql

