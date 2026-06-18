from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from backend.app.services.repository import MetadataRepository
from backend.app.services.sql_renderer import render_sql


router = APIRouter()
repo = MetadataRepository()


class SqlRenderRequest(BaseModel):
    template_id: str = Field(..., examples=["verify/verify_income_by_dimension"])
    biz_date: str = Field(..., examples=["DATE_SUB(CURRENT_DATE(),1)"])
    dimensions: list[str] = Field(default_factory=list, examples=[["tenant_id", "revenue_category"]])
    filters: list[str] = Field(default_factory=list, examples=[["is_new = 1"]])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/metrics")
def list_metrics(
    q: str | None = Query(default=None),
    metric_type: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
) -> dict[str, Any]:
    return {"items": repo.search_metrics(q=q, metric_type=metric_type, limit=limit)}


@router.get("/search")
def global_search(
    q: str = Query(..., min_length=1),
    limit: int = Query(default=8, ge=1, le=20),
) -> dict[str, Any]:
    return repo.global_search(q=q, limit=limit)


@router.get("/metrics/{metric_id}")
def get_metric(metric_id: str) -> dict[str, Any]:
    metric = repo.get_metric(metric_id)
    if not metric:
        raise HTTPException(status_code=404, detail="metric not found")
    return {
        "metric": metric,
        "detail": repo.get_metric_detail(metric),
        "lineage": repo.get_metric_lineage(metric_id),
        "dashboards": repo.get_metric_dashboards(metric),
        "related_metrics": repo.get_related_metrics(metric),
    }


@router.get("/data-sources")
def list_data_sources(
    q: str | None = Query(default=None),
    subject: str | None = Query(default=None),
    certified: bool | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
) -> dict[str, Any]:
    return {"items": repo.search_data_sources(q=q, subject=subject, certified=certified, limit=limit)}


@router.get("/data-sources-summary")
def get_data_source_summary() -> dict[str, Any]:
    return repo.data_source_summary()


@router.get("/data-sources/{table_name}")
def get_data_source(table_name: str) -> dict[str, Any]:
    source = repo.get_data_source(table_name)
    if not source:
        raise HTTPException(status_code=404, detail="data source not found")
    return {
        "data_source": source,
        "metrics": repo.get_metrics_by_table(table_name),
    }


@router.get("/data-source-chains")
def list_data_source_chains() -> dict[str, Any]:
    return {"items": repo.list_business_chains()}


@router.get("/data-source-chains/{chain_id}")
def get_data_source_chain(chain_id: str) -> dict[str, Any]:
    chain = repo.get_business_chain(chain_id)
    if not chain:
        raise HTTPException(status_code=404, detail="data source chain not found")
    return chain


@router.get("/dashboard-metrics")
def list_dashboard_metrics(
    q: str | None = Query(default=None),
    status: str | None = Query(default=None),
    dashboard_module: str | None = Query(default=None),
    definition: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
) -> dict[str, Any]:
    return {
        "items": repo.search_dashboard_metrics(
            q=q,
            status=status,
            dashboard_module=dashboard_module,
            definition=definition,
            limit=limit,
        )
    }


@router.get("/dashboard-modules")
def list_dashboard_modules() -> dict[str, Any]:
    return {"items": repo.dashboard_modules()}


@router.get("/lineage/metrics/{metric_id}")
def get_metric_lineage(metric_id: str) -> dict[str, Any]:
    if not repo.get_metric(metric_id):
        raise HTTPException(status_code=404, detail="metric not found")
    return {"items": repo.get_metric_lineage(metric_id)}


@router.get("/quality-report")
def get_quality_report() -> dict[str, Any]:
    return repo.quality_report


@router.post("/sql/render")
def render_sql_template(payload: SqlRenderRequest) -> dict[str, str]:
    try:
        sql = render_sql(
            template_id=payload.template_id,
            biz_date=payload.biz_date,
            dimensions=payload.dimensions,
            filters=payload.filters,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"sql": sql}
