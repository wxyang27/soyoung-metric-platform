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

function text(value) {
  return value === null || value === undefined || value === "" ? "-" : String(value);
}

function badges(values) {
  if (!values || values.length === 0) return "-";
  return values.map((item) => `<span class="badge">${text(item)}</span>`).join("");
}

function codeBlock(value) {
  if (!value) return "<p class='muted'>暂无 SQL</p>";
  return `<pre class="code">${text(value).replace(/[&<>]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[ch]))}</pre>`;
}

function kv(rows) {
  return `<div class="kv">${rows.map(([k, v]) => `<b>${k}</b><span>${v}</span>`).join("")}</div>`;
}

function setupTabs() {
  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((node) => node.classList.remove("active"));
      document.querySelectorAll(".panel").forEach((node) => node.classList.remove("active"));
      tab.classList.add("active");
      el(tab.dataset.tab).classList.add("active");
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
    <div class="item" data-metric-id="${metric.metric_id}">
      <div class="item-title">${metric.metric_id} ${text(metric.metric_name)}</div>
      <div class="item-meta">${text(metric.metric_type)} / ${text(metric.business_domain)}</div>
    </div>
  `).join("") || "<p class='muted'>暂无数据，请先同步并标准化元数据</p>";

  document.querySelectorAll("[data-metric-id]").forEach((item) => {
    item.addEventListener("click", () => showMetric(item.dataset.metricId));
  });
}

async function showMetric(metricId) {
  const data = await api.get(`/metrics/${metricId}`);
  const metric = data.metric;
  el("metric-detail").classList.remove("muted");
  el("metric-detail").innerHTML = `
    ${kv([
      ["指标ID", text(metric.metric_id)],
      ["指标名称", text(metric.metric_name)],
      ["类型", text(metric.metric_type)],
      ["业务域", text(metric.business_domain)],
      ["定义", text(metric.definition)],
      ["计算逻辑", text(metric.calculation_logic)],
      ["数据源", badges(metric.source_tables)],
      ["维度", badges(metric.dimensions)],
      ["看板", badges(metric.dashboards)],
      ["状态", text(metric.status)],
    ])}
    <h2>血缘</h2>
    ${data.lineage.length ? badges(data.lineage.map((item) => item.source_table)) : "<p class='muted'>暂无血缘</p>"}
    <h2>来源字段</h2>
    ${data.lineage.length ? badges([...new Set(data.lineage.flatMap((item) => item.source_fields || []))].slice(0, 80)) : "<p class='muted'>暂无字段</p>"}
    <h2>下游看板</h2>
    ${data.dashboards.length ? badges(data.dashboards.map((item) => item.dashboard_name || item.metric_name)) : "<p class='muted'>暂无看板</p>"}
    <h2>相关指标</h2>
    ${data.related_metrics.length ? badges(data.related_metrics.map((item) => `${item.metric_id} ${item.metric_name}`)) : "<p class='muted'>暂无相关指标</p>"}
    <h2>标准 SQL</h2>
    ${codeBlock(metric.raw_sql)}
  `;
}

async function loadSources() {
  const params = new URLSearchParams({ limit: "100" });
  const q = el("source-search").value.trim();
  if (q) params.set("q", q);
  if (el("source-certified").checked) params.set("certified", "true");
  const data = await api.get(`/data-sources?${params.toString()}`);
  el("source-list").innerHTML = data.items.map((source) => `
    <div class="item" data-table-name="${source.table_name}">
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
    <div class="chain-card" data-chain-id="${chain.chain_id}">
      <h3>${chain.chain_name}</h3>
      <p>${chain.description}</p>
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
    <h2>${chain.chain_name}</h2>
    <p>${chain.description}</p>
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
              <td>${text(item.data_source && item.data_source.recommendation_level)}</td>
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
      ["推荐级别", text(source.recommendation_level)],
    ])}
    <h2>关联指标</h2>
    ${data.metrics.length ? badges(data.metrics.map((item) => `${item.metric_id} ${item.metric_name}`)) : "<p class='muted'>暂无关联指标</p>"}
  `;
}

async function loadDashboards() {
  const params = new URLSearchParams({ limit: "200" });
  const q = el("dashboard-search").value.trim();
  const status = el("dashboard-status").value;
  if (q) params.set("q", q);
  if (status) params.set("status", status);
  const data = await api.get(`/dashboard-metrics?${params.toString()}`);
  el("dashboard-list").innerHTML = `
    <table>
      <thead><tr><th>看板</th><th>模块</th><th>指标</th><th>标准指标</th><th>状态</th><th>负责人</th></tr></thead>
      <tbody>
        ${data.items.map((item) => `
          <tr>
            <td>${text(item.dashboard_name)}</td>
            <td>${text(item.dashboard_module)}</td>
            <td>${text(item.metric_name)}</td>
            <td>${text(item.matched_metric_id)}</td>
            <td>${text(item.governance_status)} / ${text(item.match_confidence)}</td>
            <td>${text(item.owner)}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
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
      <tbody>${Object.entries(counts).map(([key, value]) => `<tr><td>${key}</td><td>${value}</td></tr>`).join("")}</tbody>
    </table>
    <h2>样例问题</h2>
    <table>
      <thead><tr><th>等级</th><th>类型</th><th>说明</th></tr></thead>
      <tbody>${(report.issues || []).slice(0, 80).map((issue) => `<tr><td>${issue.severity}</td><td>${issue.type}</td><td>${issue.message}</td></tr>`).join("")}</tbody>
    </table>
  `;
}

async function renderSql() {
  const dimensions = el("sql-dimensions").value.split(",").map((item) => item.trim()).filter(Boolean);
  const filters = el("sql-filters").value.split(";").map((item) => item.trim()).filter(Boolean);
  const data = await api.post("/sql/render", {
    template_id: el("sql-template").value,
    biz_date: el("sql-date").value,
    dimensions,
    filters,
  });
  el("sql-output").textContent = data.sql;
}

function setupActions() {
  el("metric-search-btn").addEventListener("click", loadMetrics);
  el("source-search-btn").addEventListener("click", loadSources);
  el("dashboard-search-btn").addEventListener("click", loadDashboards);
  el("sql-render-btn").addEventListener("click", renderSql);
}

setupTabs();
setupActions();
checkHealth();
loadMetrics();
loadSourceSummary();
loadChains();
loadSources();
loadDashboards();
loadQualityReport();
