const api = {
  async get(path) {
    const res = await fetch(`/api${path}`);
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },
  async post(path, body) {
    const res = await fetch(`/api${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },
};

function el(id) {
  return document.getElementById(id);
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    "\"": "&quot;",
    "'": "&#039;",
  }[ch]));
}

function text(value) {
  return value === null || value === undefined || value === "" ? "-" : escapeHtml(value);
}

function badges(values) {
  if (!values || values.length === 0) return "<span class='muted'>暂无</span>";
  return values.map((item) => `<span class="badge">${text(item)}</span>`).join("");
}

function metricTypeLabel(value) {
  return {
    atomic: "原子指标",
    derived: "衍生指标",
    composite: "复合指标",
    profile_field: "画像字段",
  }[value] || text(value);
}

function metricStatusLabel(value) {
  return {
    draft: "草稿",
    reviewing: "评审中",
    published: "已发布",
    changing: "变更中",
    deprecated: "已废弃",
  }[value] || text(value);
}

function governanceStatusLabel(value) {
  return {
    pending: "待治理",
    mapped: "已映射",
    needs_new_metric: "待新增指标",
    conflict: "冲突",
  }[value] || text(value);
}

function confidenceLabel(value) {
  return {
    exact: "精确匹配",
    high: "高置信",
    medium: "中置信",
    low: "低置信",
    none: "未匹配",
  }[value] || text(value);
}

function statusPill(status, confidence) {
  const level = status === "mapped" ? "ok" : status === "conflict" ? "danger" : "warn";
  return `<span class="status-pill ${level}">${governanceStatusLabel(status)}</span><span class="confidence-text">${confidenceLabel(confidence)}</span>`;
}

function starRating(level, score) {
  const raw = String(level || "").toUpperCase();
  let count = raw.includes("P0") || raw.includes("核心") || raw.includes("首选") ? 3 : raw.includes("P1") ? 2 : raw.includes("P2") ? 1 : 0;
  if (!count && Number(score) >= 85) count = 3;
  if (!count && Number(score) >= 75) count = 2;
  if (!count) count = 1;
  return `<span class="stars" title="${text(level || "推荐候选")}">${"★".repeat(count)}${"☆".repeat(3 - count)}</span>`;
}

function codeBlock(value) {
  if (!value) return "<p class='muted'>暂无 SQL</p>";
  return `<pre class="code">${escapeHtml(value)}</pre>`;
}

function kv(rows) {
  return `<div class="kv">${rows.map(([k, v]) => `<div class="kv-row"><b>${text(k)}</b><span>${v}</span></div>`).join("")}</div>`;
}

function section(title, content) {
  return `
    <section class="detail-section">
      <h3>${text(title)}</h3>
      ${content}
    </section>
  `;
}

function linkOrText(value) {
  if (!value) return "-";
  const safeValue = text(value);
  if (/^https?:\/\//i.test(String(value))) {
    return `<a href="${escapeHtml(value)}" target="_blank" rel="noreferrer">${safeValue}</a>`;
  }
  return safeValue;
}

function dashboardLink(value) {
  if (!value) return "-";
  if (/^https?:\/\//i.test(String(value))) {
    return `<a class="table-link" href="${escapeHtml(value)}" target="_blank" rel="noreferrer">打开看板</a>`;
  }
  return text(value);
}

function activateTab(tabId) {
  document.querySelectorAll(".tab").forEach((node) => node.classList.remove("active"));
  document.querySelectorAll(".panel").forEach((node) => node.classList.remove("active"));
  const tab = document.querySelector(`.tab[data-tab="${tabId}"]`);
  if (tab) tab.classList.add("active");
  el(tabId).classList.add("active");
}

function setupTabs() {
  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      activateTab(tab.dataset.tab);
    });
  });
}

async function checkHealth() {
  try {
    await api.get("/health");
    el("api-status").textContent = "API 正常";
  } catch {
    el("api-status").textContent = "API 异常";
  }
}

async function loadMetrics() {
  const params = new URLSearchParams({ limit: "100" });
  const q = el("metric-search").value.trim();
  const type = el("metric-type").value;
  if (q) params.set("q", q);
  if (type) params.set("metric_type", type);
  const data = await api.get(`/metrics?${params.toString()}`);
  el("metric-list").innerHTML = data.items.map((metric) => `
    <div class="item" data-metric-id="${text(metric.metric_id)}">
      <div class="item-title">${text(metric.metric_id)} ${text(metric.metric_name)}</div>
      <div class="item-meta">${metricTypeLabel(metric.metric_type)} / ${text(metric.business_domain)}</div>
    </div>
  `).join("") || "<p class='muted'>暂无数据，请先同步并标准化元数据</p>";

  document.querySelectorAll("[data-metric-id]").forEach((item) => {
    item.addEventListener("click", () => showMetric(item.dataset.metricId));
  });
}

function renderRecommendedTables(tables) {
  if (!tables || tables.length === 0) return "<p class='muted'>暂无推荐表</p>";
  return `
    <div class="table compact-table">
      <table>
        <thead><tr><th>推荐表</th><th>层级</th><th>主题</th><th>推荐理由</th><th>推荐级别</th></tr></thead>
        <tbody>
          ${tables.map((table) => `
            <tr>
              <td>${text(table.table_name)}</td>
              <td>${text(table.layer_code)}</td>
              <td>${text(table.subject)}</td>
              <td>${text(table.reason)}</td>
              <td>${starRating(table.recommendation_level, table.score)}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}

function renderUpstreamTables(tables) {
  if (!tables || tables.length === 0) return "<p class='muted'>暂无上游数据表</p>";
  return `
    <div class="table compact-table">
      <table>
        <thead><tr><th>表名</th><th>层级</th><th>主题</th><th>负责人</th><th>可信度</th><th>依赖字段</th></tr></thead>
        <tbody>
          ${tables.map((table) => `
            <tr>
              <td>${text(table.table_name)}</td>
              <td>${text(table.layer_code)}</td>
              <td>${text(table.subject)}</td>
              <td>${text(table.owner)}</td>
              <td>${text(table.confidence || table.trust_level)}</td>
              <td>${badges((table.fields || []).slice(0, 12))}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}

function renderRelatedMetricCompare(metrics) {
  if (!metrics || metrics.length === 0) return "<p class='muted'>暂无相似指标</p>";
  return `
    <div class="table compact-table">
      <table>
        <thead><tr><th>指标</th><th>业务域</th><th>定义</th><th>来源表</th></tr></thead>
        <tbody>
          ${metrics.slice(0, 8).map((metric) => `
            <tr>
              <td><button class="link-button" data-related-metric-id="${text(metric.metric_id)}">${text(metric.metric_id)} ${text(metric.metric_name)}</button></td>
              <td>${text(metric.business_domain)}</td>
              <td>${text(metric.definition)}</td>
              <td>${badges((metric.source_tables || []).slice(0, 3))}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}

function renderDashboards(dashboards) {
  if (!dashboards || dashboards.length === 0) return "<p class='muted'>暂无下游看板</p>";
  return `
    <div class="table compact-table">
      <table>
        <thead><tr><th>看板</th><th>模块</th><th>看板指标</th><th>链接</th><th>负责人</th><th>状态</th></tr></thead>
        <tbody>
          ${dashboards.map((item) => `
            <tr>
              <td>${text(item.dashboard_name)}</td>
              <td>${text(item.dashboard_module)}</td>
              <td>${text(item.metric_name)}</td>
              <td>${linkOrText(item.dashboard_url)}</td>
              <td>${text(item.owner)}</td>
              <td>${statusPill(item.governance_status, item.match_confidence)}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}

function renderSourceDocuments(documents) {
  if (!documents || documents.length === 0) return "<p class='muted'>暂无口径来源文档</p>";
  return `
    <div class="doc-list">
      ${documents.map((doc) => `
        <a class="doc-link" href="${escapeHtml(doc.url)}" target="_blank" rel="noreferrer">
          <span>${text(doc.name)}</span>
          <small>${text(doc.type)}</small>
        </a>
      `).join("")}
    </div>
  `;
}

async function showMetric(metricId) {
  const data = await api.get(`/metrics/${metricId}`);
  const metric = data.metric;
  const detail = data.detail || {};
  el("metric-detail").classList.remove("muted");
  el("metric-detail").innerHTML = `
    <div class="detail-hero">
      <div>
        <p class="eyebrow">${metricTypeLabel(metric.metric_type)} / ${text(metric.business_domain)}</p>
        <h3>${text(metric.metric_id)} ${text(metric.metric_name)}</h3>
        <p>${text(metric.definition)}</p>
      </div>
      <div class="owner-card">
        <span>负责人</span>
        <strong>${badges(detail.owners || [metric.owner])}</strong>
      </div>
    </div>

    ${section("基础信息", kv([
      ["英文名", text(metric.metric_name_en)],
      ["单位", text(metric.unit)],
      ["数据类型", text(metric.data_type)],
      ["状态", `<span class="status-pill ok">${metricStatusLabel(metric.status)}</span>`],
      ["版本", text(metric.version)],
      ["更新时间", text(metric.updated_at)],
      ["计算逻辑", text(metric.calculation_logic)],
      ["维度", badges(metric.dimensions)],
      ["备注", text(metric.notes)],
    ]))}

    ${section("上游数据表", renderUpstreamTables(detail.upstream_tables))}
    ${section("依赖字段", badges(detail.dependent_fields))}
    ${section("表推荐", renderRecommendedTables(detail.recommended_tables))}
    ${section("标准 SQL", codeBlock(detail.standard_sql || metric.raw_sql))}
    ${section("下游看板", renderDashboards(detail.downstream_dashboards || data.dashboards))}
    ${section("口径来源文档", renderSourceDocuments(detail.source_documents))}
    ${section("相似指标对比", renderRelatedMetricCompare(data.related_metrics))}
  `;

  document.querySelectorAll("[data-related-metric-id]").forEach((button) => {
    button.addEventListener("click", () => showMetric(button.dataset.relatedMetricId));
  });
}

async function loadSources() {
  const params = new URLSearchParams({ limit: "100" });
  const q = el("source-search").value.trim();
  if (q) params.set("q", q);
  if (el("source-certified").checked) params.set("certified", "true");
  const data = await api.get(`/data-sources?${params.toString()}`);
  el("source-list").innerHTML = data.items.map((source) => `
    <div class="item" data-table-name="${text(source.table_name)}">
      <div class="item-title">${text(source.table_name)}</div>
      <div class="item-meta">${text(source.layer_code)} / ${text(source.subject)} / ${source.is_certified ? "核心认证" : "普通表"}</div>
    </div>
  `).join("") || "<p class='muted'>暂无数据，请先同步并标准化元数据</p>";

  document.querySelectorAll("[data-table-name]").forEach((item) => {
    item.addEventListener("click", () => showSource(item.dataset.tableName));
  });
}

async function loadSourceSummary() {
  const summary = await api.get("/data-sources-summary");
  el("source-summary").innerHTML = `
    <div class="summary-card"><b>${summary.total || 0}</b><span>数据源表</span></div>
    <div class="summary-card"><b>${summary.certified || 0}</b><span>核心认证表</span></div>
    <div class="summary-card"><b>${Object.keys(summary.subjects || {}).length}</b><span>主题数</span></div>
    <div class="summary-card"><b>${Object.keys(summary.layers || {}).length}</b><span>数仓层级</span></div>
  `;
}

async function loadChains() {
  const data = await api.get("/data-source-chains");
  el("chain-list").innerHTML = data.items.map((chain) => `
    <div class="chain-card" data-chain-id="${text(chain.chain_id)}">
      <h3>${text(chain.chain_name)}</h3>
      <p>${text(chain.description)}</p>
      <p>${chain.table_count} 张链路表，${chain.certified_count} 张核心认证表</p>
    </div>
  `).join("");
  document.querySelectorAll("[data-chain-id]").forEach((item) => {
    item.addEventListener("click", () => showChain(item.dataset.chainId));
  });
}

async function showChain(chainId) {
  const chain = await api.get(`/data-source-chains/${chainId}`);
  el("source-detail").classList.remove("muted");
  el("source-detail").innerHTML = `
    <h2>${text(chain.chain_name)}</h2>
    <p>${text(chain.description)}</p>
    <div class="table">
      <table>
        <thead><tr><th>表名</th><th>层级</th><th>主题</th><th>关联指标数</th><th>推荐级别</th></tr></thead>
        <tbody>
          ${chain.tables_detail.map((item) => `
            <tr>
              <td>${text(item.table_name)}</td>
              <td>${text(item.data_source && item.data_source.layer_code)}</td>
              <td>${text(item.data_source && item.data_source.subject)}</td>
              <td>${item.metric_count}</td>
              <td>${starRating(item.data_source && item.data_source.recommendation_level)}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}

async function showSource(tableName) {
  const data = await api.get(`/data-sources/${tableName}`);
  const source = data.data_source;
  el("source-detail").classList.remove("muted");
  el("source-detail").innerHTML = `
    ${kv([
      ["表名", text(source.table_name)],
      ["层级", `${text(source.layer_code)} / ${text(source.layer_name)}`],
      ["主题", text(source.subject)],
      ["粒度", text(source.grain)],
      ["用途", text(source.usage)],
      ["Owner", text(source.owner)],
      ["可信等级", text(source.trust_level)],
      ["推荐级别", starRating(source.recommendation_level)],
    ])}
    <h2>关联指标</h2>
    ${data.metrics.length ? badges(data.metrics.map((item) => `${item.metric_id} ${item.metric_name}`)) : "<p class='muted'>暂无关联指标</p>"}
  `;
}

async function loadDashboards() {
  const params = new URLSearchParams({ limit: "200" });
  const q = el("dashboard-search").value.trim();
  const status = el("dashboard-status").value;
  const module = el("dashboard-module").value;
  const definition = el("dashboard-definition").value.trim();
  if (q) params.set("q", q);
  if (status) params.set("status", status);
  if (module) params.set("dashboard_module", module);
  if (definition) params.set("definition", definition);
  const data = await api.get(`/dashboard-metrics?${params.toString()}`);
  el("dashboard-list").innerHTML = `
    <table class="dashboard-table">
      <colgroup>
        <col class="dash-name" />
        <col class="dash-link" />
        <col class="dash-module" />
        <col class="dash-metric" />
        <col class="dash-definition" />
        <col class="dash-standard" />
        <col class="dash-status" />
        <col class="dash-owner" />
      </colgroup>
      <thead><tr><th>看板</th><th>链接</th><th>模块</th><th>看板指标</th><th>指标定义</th><th>标准指标</th><th>看板指标状态</th><th>负责人</th></tr></thead>
      <tbody>
        ${data.items.map((item) => `
          <tr>
            <td>${text(item.dashboard_name)}</td>
            <td>${dashboardLink(item.dashboard_url)}</td>
            <td>${text(item.dashboard_module)}</td>
            <td>${text(item.metric_name)}</td>
            <td>${text(item.metric_definition)}</td>
            <td>${text(item.matched_metric_id)}</td>
            <td>${statusPill(item.governance_status, item.match_confidence)}</td>
            <td>${text(item.owner)}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
}

async function loadDashboardModules() {
  const data = await api.get("/dashboard-modules");
  const options = (data.items || []).map((item) => `<option value="${text(item)}">${text(item)}</option>`).join("");
  el("dashboard-module").innerHTML = `<option value="">全部模块</option>${options}`;
}

async function loadQualityReport() {
  const report = await api.get("/quality-report");
  const summary = report.summary || {};
  const counts = report.issue_counts || {};
  el("quality-summary").innerHTML = `
    <div class="summary-card"><b>${summary.metrics || 0}</b><span>指标/画像字段</span></div>
    <div class="summary-card"><b>${summary.data_sources || 0}</b><span>数据源表</span></div>
    <div class="summary-card"><b>${summary.dashboard_metrics || 0}</b><span>看板指标</span></div>
    <div class="summary-card"><b>${(report.issues || []).length}</b><span>质量问题</span></div>
  `;
  el("quality-issues").innerHTML = `
    <h2>问题类型统计</h2>
    <table>
      <thead><tr><th>问题类型</th><th>数量</th></tr></thead>
      <tbody>${Object.entries(counts).map(([key, value]) => `<tr><td>${text(key)}</td><td>${value}</td></tr>`).join("")}</tbody>
    </table>
    <h2>样例问题</h2>
    <table>
      <thead><tr><th>等级</th><th>类型</th><th>说明</th></tr></thead>
      <tbody>${(report.issues || []).slice(0, 80).map((issue) => `<tr><td>${text(issue.severity)}</td><td>${text(issue.type)}</td><td>${text(issue.message)}</td></tr>`).join("")}</tbody>
    </table>
  `;
}

async function renderSql() {
  const dimensions = Array.from(document.querySelectorAll(".dimension-picker input:checked")).map((item) => item.value);
  const filters = el("sql-filters").value.split(";").map((item) => item.trim()).filter(Boolean);
  const data = await api.post("/sql/render", {
    template_id: el("sql-template").value,
    biz_date: el("sql-date").value,
    dimensions,
    filters,
  });
  el("sql-output").textContent = data.sql;
}

async function copySql() {
  const sql = el("sql-output").textContent.trim();
  if (!sql || sql === "等待生成 SQL") {
    el("sql-copy-status").textContent = "请先生成 SQL";
    return;
  }
  try {
    await navigator.clipboard.writeText(sql);
    el("sql-copy-status").textContent = "已复制";
  } catch {
    const range = document.createRange();
    range.selectNodeContents(el("sql-output"));
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    el("sql-copy-status").textContent = "已选中，可手动复制";
  }
}

async function runGlobalSearch() {
  const q = el("global-search-input").value.trim();
  if (!q) {
    el("global-search-results").classList.add("muted");
    el("global-search-results").innerHTML = "输入关键词后查看匹配的指标、数据源和看板";
    return;
  }
  const data = await api.get(`/search?${new URLSearchParams({ q, limit: "6" }).toString()}`);
  el("global-search-results").classList.remove("muted");
  el("global-search-results").innerHTML = `
    <div class="search-column">
      <h3>指标</h3>
      ${(data.metrics || []).map((item) => `<button class="search-result" data-search-metric-id="${text(item.metric_id)}">${text(item.metric_id)} ${text(item.metric_name)}<small>${text(item.business_domain)}</small></button>`).join("") || "<p class='muted'>暂无匹配</p>"}
    </div>
    <div class="search-column">
      <h3>数据源</h3>
      ${(data.data_sources || []).map((item) => `<button class="search-result" data-search-table-name="${text(item.table_name)}">${text(item.table_name)}<small>${text(item.layer_code)} / ${text(item.subject)}</small></button>`).join("") || "<p class='muted'>暂无匹配</p>"}
    </div>
    <div class="search-column">
      <h3>看板</h3>
      ${(data.dashboards || []).map((item) => `<button class="search-result" data-search-dashboard-q="${text(item.dashboard_name)}">${text(item.dashboard_name)}<small>${text(item.metric_name)}</small></button>`).join("") || "<p class='muted'>暂无匹配</p>"}
    </div>
  `;

  document.querySelectorAll("[data-search-metric-id]").forEach((button) => {
    button.addEventListener("click", () => {
      activateTab("metrics");
      showMetric(button.dataset.searchMetricId);
    });
  });
  document.querySelectorAll("[data-search-table-name]").forEach((button) => {
    button.addEventListener("click", () => {
      activateTab("sources");
      showSource(button.dataset.searchTableName);
    });
  });
  document.querySelectorAll("[data-search-dashboard-q]").forEach((button) => {
    button.addEventListener("click", async () => {
      activateTab("dashboards");
      el("dashboard-search").value = button.dataset.searchDashboardQ;
      await loadDashboards();
    });
  });
}

function setupActions() {
  el("global-search-btn").addEventListener("click", runGlobalSearch);
  el("global-search-input").addEventListener("keydown", (event) => {
    if (event.key === "Enter") runGlobalSearch();
  });
  el("metric-search-btn").addEventListener("click", loadMetrics);
  el("source-search-btn").addEventListener("click", loadSources);
  el("dashboard-search-btn").addEventListener("click", loadDashboards);
  el("dashboard-module").addEventListener("change", loadDashboards);
  el("sql-date-preset").addEventListener("change", () => {
    if (el("sql-date-preset").value) el("sql-date").value = el("sql-date-preset").value;
  });
  el("sql-render-btn").addEventListener("click", renderSql);
  el("sql-copy-btn").addEventListener("click", copySql);
}

setupTabs();
setupActions();
checkHealth();
loadMetrics();
loadSourceSummary();
loadChains();
loadSources();
loadDashboardModules();
loadDashboards();
loadQualityReport();
