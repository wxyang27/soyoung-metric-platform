# 新氧经管中心指标平台

本仓库用于建设新氧经管中心指标治理平台，面向商业分析、数据产品、数据仓库同事，以及后续 AI 数据助手使用。

平台目标是把分散在飞书表格、云文档、SQL、BI 看板中的指标与数据链路沉淀为统一资产，覆盖：

- 指标资产中心：原子指标、衍生指标、复合指标、用户画像字段、维度字典。
- 数据源地图：连锁核心表、全库表资产、表 Owner、层级、主题、用途。
- 指标血缘：指标 -> SQL -> 字段 -> 表 -> 主题域 -> 看板。
- SQL 生成：基于标准指标、维度、过滤条件生成可复用 SQL。
- 看板映射治理：将看板指标绑定到标准指标，识别重复指标和非标口径。
- AI 问数底座：为 `soyoung_data_assistant` 提供可信指标与数据链路知识。

## 当前实现状态

第一阶段先做一个可用的 MVP，即“最小可行版本”。重点不是一次性做完整企业级指标平台，而是先让核心用户能查指标、查表、拿 SQL、治理看板口径。

目前已实现：

1. 已固化 PRD 与 MVP 范围。
2. 已定义指标、维度、数据源、看板、血缘的元数据模型。
3. 已打通飞书指标字典和数据仓库表合集的同步链路。
4. 已实现 raw 元数据到 normalized 元数据的标准化脚本。
5. 已实现基础指标血缘生成。
6. 已实现后端 API MVP。
7. 已实现前端静态 MVP。
8. 已实现 SQL 模板预览与渲染。
9. 已实现元数据质量校验报告。
10. 已实现看板指标自动匹配和候选推荐。
11. 已增强指标详情：SQL、来源字段、下游看板、相关指标。
12. 已增强数据源地图：核心链路、主题/层级统计、链路表影响指标。

本地已验证的数据规模：

- 指标与用户画像字段：263 条。
- 标准维度：10 条。
- 数据源表资产：5687 张。
- 看板指标：288 条。
- 基础指标血缘：365 条。
- 核心数据链路：6 条，覆盖支付、核销、品项、门店、私域、供应链。
- 看板匹配建议：已为看板指标生成自动匹配结果与候选标准指标。
- 元数据质量问题：已生成质量报告，供治理排期使用。

## 如何运行

### 1. 元数据同步

先确保本机已安装 `lark-cli`，并完成飞书用户身份授权。

```bash
python ingestion/feishu/sync_feishu_sheets.py
```

同步内容包括：

- 原子指标
- 衍生指标
- 用户画像字段
- 维度字典
- 数据源目录
- 看板指标映射
- 数据仓库全库表资产

原始同步结果会落到 `metadata/**/*.raw.json`，默认不提交到 Git。

### 2. 元数据标准化

```bash
python ingestion/normalize_metadata.py
```

该步骤会生成：

- `metadata/metrics/metrics.normalized.json`
- `metadata/dimensions/dimensions.normalized.json`
- `metadata/data_sources/data_sources.normalized.json`
- `metadata/dashboards/dashboard_metrics.normalized.json`

### 3. 指标血缘建设

```bash
python ingestion/build_lineage.py
```

该步骤会生成：

- `metadata/lineage/metric_lineage.lineage.json`

### 4. 看板指标自动匹配

```bash
python ingestion/match_dashboard_metrics.py
```

该步骤会生成：

- `metadata/dashboards/dashboard_metrics.matched.json`
- `metadata/dashboards/dashboard_metric_match_suggestions.json`

匹配逻辑包括：

- 指标名称标准化。
- 名称精确匹配。
- 包含关系匹配。
- 名称与定义相似度匹配。
- 输出 Top 候选标准指标。

如需从经管中心看板梳理表更新实际看板跳转链接，继续执行：

```bash
python ingestion/update_dashboard_links.py
```

该步骤会读取飞书表格中的 `看板链接` URL 对象，并回写到本地看板元数据。

### 5. 元数据质量校验

```bash
python ingestion/validate_metadata.py
```

该步骤会生成：

- `metadata/reports/metadata_quality_report.json`
- `docs/operations/metadata_quality_report.md`

当前校验项包括：

- 指标 ID 是否重复。
- 指标是否缺少定义、SQL、来源表。
- 来源表是否存在于数据源地图。
- 指标是否生成血缘。
- 看板指标是否绑定标准指标。
- 核心数据源是否缺少 Owner。

### 6. 后端 API MVP

安装依赖：

```bash
pip install -r requirements.txt
```

启动服务：

```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

已实现接口：

- `GET /metrics`：指标搜索。
- `GET /metrics/{metric_id}`：指标详情，返回上游数据表、依赖字段、标准 SQL、下游看板、口径来源文档、负责人。
- `GET /search`：全局搜索指标、数据源和看板。
- `GET /data-sources`：数据源搜索。
- `GET /data-sources/{table_name}`：数据源详情。
- `GET /dashboard-metrics`：看板指标治理列表。
- `GET /dashboard-modules`：看板模块枚举，用于看板治理筛选。
- `GET /lineage/metrics/{metric_id}`：指标血缘。
- `GET /quality-report`：元数据质量报告。
- `GET /data-sources-summary`：数据源地图统计。
- `GET /data-source-chains`：核心业务链路列表。
- `GET /data-source-chains/{chain_id}`：核心业务链路详情。
- `POST /sql/render`：基于指标、维度、过滤条件生成 SQL。

健康检查：

```bash
curl http://127.0.0.1:8000/api/health
```

### 7. 前端 MVP

启动后端后，打开：

```text
http://127.0.0.1:8000/
```

已实现四个页面：

- 指标搜索页：按指标名称、ID、业务域、数据源、看板搜索。
- 全局搜索框：统一搜索指标、数据源和看板，并支持跳转到对应详情。
- 指标详情页：展示定义、口径、负责人、上游数据表、依赖字段、表推荐、标准 SQL、下游看板、口径来源文档、相似指标对比。
- 数据源地图页：展示核心表、全库表资产、层级、主题、Owner、核心业务链路。
- 看板治理页：支持按看板模块、指标定义、治理状态筛选，展示实际看板链接、标准指标匹配状态和匹配置信度。
- 质量报告页：展示元数据质量问题统计和样例问题。
- SQL 生成页：支持时间参数快捷项、维度复选、过滤条件和一键复制 SQL。

## 后续实现步骤

### 1. 看板指标治理闭环

- 以 288 个看板指标为第一批治理对象。
- 人工确认匹配结果。
- 对无法匹配的指标标记为“待新增标准指标”。
- 输出治理进度：已匹配、待确认、冲突、待新增、废弃。

### 2. 元数据质量修复

- 根据 `docs/operations/metadata_quality_report.md` 修复高优问题。
- 优先处理缺少来源表、缺少 SQL、看板指标未映射、核心表缺 Owner。
- 将治理结果反写到标准指标字典或平台维护层。

### 3. AI 数据助手集成

- 将标准指标、维度、数据源、SQL 模板导出为 AI 可读取的知识包。
- 让 `soyoung_data_assistant` 优先查询指标平台元数据。
- 支持问答场景：查指标定义、解释口径、生成 SQL、定位数据源、解释看板指标。

### 4. 前端能力增强

- 支持数据源血缘图。
- 支持看板指标人工匹配标准指标。
- 支持治理进度统计。
- 支持质量问题按类型、责任人、主题筛选。

## 目录说明

```text
docs/                 PRD、架构、调研、运维文档
metadata/             元数据种子、JSON Schema、标准化结果
sql_templates/        按业务域沉淀的 SQL 模板
ingestion/            飞书和数仓元数据同步脚本
backend/              后端 API、领域模型、服务与测试
frontend/             前端页面、组件、接口服务与样式
scripts/              本地工具脚本
tests/                跨模块测试与样例数据
```

## 当前建议优先级

当前最优先做三件事：

1. 做看板指标人工确认和回写机制。
2. 按质量报告修复核心指标缺口。
3. 做数据源血缘图和治理进度统计。
