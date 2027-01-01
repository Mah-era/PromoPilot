const $ = (id) => document.getElementById(id),
  esc = (x) =>
    String(x ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;"),
  icon = (n) => `<i data-lucide="${n}"></i>`,
  btn = (text, action, i = "", cls = "") =>
    `<button type="button" class="${cls}" onclick="${esc(action)}">${i ? icon(i) : ""}${text}</button>`;
const pages = [
    "Executive Overview",
    "Promotion Performance",
    "Demand & Uplift",
    "Pricing & Cannibalisation",
    "Trade Spend",
    "Channel Intelligence",
    "Retailer Incentives",
    "Experiment Analysis",
    "Budget Optimizer",
    "Scenario Lab",
    "Data Workspace",
  ],
  icons =
    "panels-top-left megaphone chart-spline tags wallet network store flask-conical sliders-horizontal layers database".split(
      " ",
    ),
  groups = { 0: "Workspace", 1: "Analytics", 6: "Planning", 10: "Data" },
  palette = ["#003049", "#669bbc", "#790000", "#c1111f", "#fdf1d5", "#669bbc"],
  methods = [
    "Retailer incentives",
    "Consumer discounts",
    "Visibility campaigns",
    "Product bundling",
    "Sampling campaigns",
  ];
const labels = {
  spend: "Trade spend",
  revenue: "Incremental revenue",
  profit: "Incremental profit",
  roi: "Promotion ROI",
  uplift: "Sales uplift",
  utilization: "Budget utilization",
  method: "Mechanism",
  sku: "SKU",
  units: "Incremental units",
  actual: "Actual units",
  net: "Net revenue",
  required: "Break-even units",
  gap: "Required extra units",
  dip: "Post-promo loss",
  forward: "Forward buying",
  cannibalisation: "Substitution loss",
  sustained: "Net uplift",
  ratePct: "Rate (%)",
  change: "Price change (%)",
  responsePct: "Response (%)",
  winRate: "Break-even rate",
  perCampaign: "Profit / campaign",
  low: "Lower bound",
  high: "Upper bound",
  effect: "Effect size",
  p: "P-value",
  mae: "MAE",
  rmse: "RMSE",
  wape: "WAPE",
  mde: "MDE",
  households: "New households",
  adoption: "First buyers",
  clearance: "Stock cleared",
  breakResponse: "Break-even response",
};
const tips = {
  spend: "Price concessions plus separately incurred costs",
  revenue: "Net revenue less baseline revenue",
  profit:
    "Incremental contribution less separate expenses, substitution and post-promo losses",
  roi: "Total incremental profit divided by total economic trade investment",
  uplift: "Incremental units divided by baseline units",
  utilization: "Investment divided by planned spend",
};
const metric = (k) =>
    labels[k] ||
    k.replace(/([A-Z])/g, " $1").replace(/^./, (a) => a.toUpperCase()),
  money =
    "shift spend revenue profit gross net cogs contribution expenses baseContribution actualContribution concession cannibalisation dip price cost realized variable fixed planned remaining variance amount payout costPerUnit requiredRevenue breakRevenue perCampaign Historical Manual Equal profitDelta baseRevenue budget unallocated".split(
      " ",
    ),
  percent =
    "roi uplift utilization margin requiredUplift safety sustained displacementRate intensity rate discount relative power winRate wape breakResponse marginal lastMarginal".split(
      " ",
    );
let page = 0,
  M,
  D,
  F = JSON.parse(localStorage.promoPilotFilters || "null"),
  charts = {},
  tables = {},
  idx = 0,
  seq = 0,
  planData = null,
  config = {},
  chosen = [],
  analysis = {},
  focusId = "",
  geo,
  viewTab = 0;
const dialog = document.querySelector("dialog"),
  content = $("content");
function fmt(k, x, short = false) {
  if (x == null || (typeof x == "number" && !Number.isFinite(x))) return "—";
  if (typeof x != "number") return esc(x);
  if (percent.includes(k)) return (x * 100).toFixed(1) + "%";
  if (
    [
      "p",
      "bias",
      "mae",
      "rmse",
      "validation",
      "effect",
      "arc",
      "mde",
      "beta",
    ].includes(k)
  )
    return x.toFixed(4);
  let a = Math.abs(x),
    isMoney = money.includes(k),
    mode = short ? "Compact" : $("format").value,
    div =
      mode == "Compact"
        ? a >= 1e9
          ? 1e9
          : a >= 1e6
            ? 1e6
            : a >= 1e3
              ? 1e3
              : 1
        : mode == "South Asian" && isMoney
          ? a >= 1e7
            ? 1e7
            : a >= 1e5
              ? 1e5
              : 1
          : 1;
  return (
    (x < -0.00001 ? "−" : "") +
    (isMoney ? "৳" : "") +
    (a / div).toLocaleString(mode == "South Asian" ? "en-IN" : "en-US", {
      maximumFractionDigits: 2,
      minimumFractionDigits: div == 1 || mode == "South Asian" ? 0 : 2,
    }) +
    {
      1: "",
      1000: "K",
      100000: " lakh",
      1000000: "M",
      10000000: " crore",
      1000000000: "B",
    }[div]
  );
}
function toast(t) {
  $("toast").textContent = t;
  $("toast").hidden = false;
  setTimeout(() => ($("toast").hidden = true), 4800);
}
const processor = new Worker("worker.js"),
  pending = new Map();
let job = 0;
processor.onmessage = ({ data: { message, id, error, result } }) => {
  if (message) {
    content.textContent = message;
    return;
  }
  const { resolve, reject } = pending.get(id);
  pending.delete(id);
  if (error) reject(Error(error));
  else resolve(result);
};
processor.onerror = (e) => {
  for (const task of pending.values()) task.reject(Error(e.message));
  pending.clear();
};
async function api(op, data = {}) {
  let files = [],
    body = { filters: F || {}, ...data };
  if (data instanceof FormData) {
    files = data.getAll("files");
    body = {
      names: files.map((f) => f.name),
      mapping: data.get("mapping") || "{}",
    };
  }
  const result = await new Promise((resolve, reject) => {
    const id = ++job;
    pending.set(id, { resolve, reject });
    processor.postMessage({ id, op, payload: JSON.stringify(body), files });
  });
  return op === "export" ? new Blob([result]) : JSON.parse(result);
}
window.onunhandledrejection = (e) => {
  if (document.body.classList.contains("starting")) {
    content.innerHTML =
      'Unable to start this workspace. Check your network and browser storage. <button onclick="location.reload()">Retry</button>';
  }
  toast(e.reason.message);
  if (dialog.open)
    $("drawer").insertAdjacentHTML(
      "beforeend",
      "<p class=neg>" + esc(e.reason.message) + "</p>",
    );
};
function show(title, html, kind = "") {
  dialog.className = kind;

  $("drawer").innerHTML = `<h2 id=drawerTitle>${esc(title)}</h2>${html}`;
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
  paint();
}
dialog.onclose = () => (focusId = "");
function panel(title, body, w = 12, action = "") {
  return `<section class="span-${w}" style="--w:${w}"><div class=bar><h2>${title}</h2>${action}</div>${body}</section>`;
}
const grid = (...a) => "<div class=grid>" + a.join("") + "</div>",
  fields = (...a) => "<div class=fields>" + a.join("") + "</div>",
  note = (t) => "<div class=note>" + t + "</div>",
  opts = (a, v) =>
    a
      .map(
        (x) =>
          `<option value="${esc(x)}" ${x == v ? "selected" : ""}>${esc(x)}</option>`,
      )
      .join(""),
  sel = (id, title, a, v, act = "") =>
    `<label>${title}<select id="${id}" onchange="${act}">${opts(a, v)}</select></label>`,
  input = (
    id,
    title,
    v,
    min = 0,
    max = Number.MAX_VALUE,
    step = "any",
    act = "",
  ) =>
    `<label>${title}<input id="${id}" type=number value="${esc(v ?? "")}" min="${min}" max="${max}" step="${step}" onchange="${act}"></label>`,
  num = (id) => {
    if (!$(id).reportValidity() || !$(id).value) throw Error("Check " + id);
    return +$(id).value;
  };
function cards(o, keys, trends = false) {
  return (
    '<div class="cards ' +
    (trends ? (keys.includes(" ") ? "six" : "support") : "") +
    '">' +
    keys
      .split(" ")
      .map((k) => {
        let delta = "",
          spark = "",
          v = o[k],
          prev = D?.prior?.[k];
        if (trends) {
          let diff = percent.includes(k)
            ? (v - prev) * 100
            : ((v - prev) / Math.abs(prev)) * 100;
          delta =
            prev == null || v == null || !isFinite(diff)
              ? "<small>No comparison</small>"
              : `<span class="${["spend", "utilization"].includes(k) ? "muted" : diff >= 0 ? "pos" : "neg"}">${diff >= 0 ? "↗ +" : "↘ "}${diff.toFixed(1)}${percent.includes(k) ? " pp" : "%"}</span>`;
          const tint = ["profit", "roi", "uplift"].includes(k)
            ? "#003049"
            : "#669bbc";
          let a = D.groups.month.map((x) => x[k]);
          if (a.length > 1)
            spark = chart(
              {
                grid: { left: 0, top: 3, right: 0, bottom: 1 },
                xAxis: {
                  type: "category",
                  show: false,
                  data: D.groups.month.map((x) => x.month),
                  boundaryGap: false,
                },
                yAxis: { show: false, scale: true },
                series: [
                  {
                    name: metric(k),
                    data: a,
                    type: "line",
                    showSymbol: false,
                    smooth: 0.24,
                    color: tint,
                    lineStyle: { width: 1.8 },
                    tooltip: { valueFormatter: (v) => fmt(k, v) },
                    areaStyle: { color: wash(tint), origin: "start" },
                  },
                ],
              },
              "spark",
            );
        }
        return `<div class=card data-key="${k}" title="${tips[k] || metric(k)}"><small>${metric(k)} ${tips[k] ? icon("info") : ""}</small><b title="${v}" style="--digits:${fmt(k, v).length}">${fmt(k, v)}</b>${delta}${spark}</div>`;
      })
      .join("") +
    "</div>"
  );
}
function wash(color) {
  return new echarts.graphic.LinearGradient(0, 0, 0, 1, [
    { offset: 0, color: color + "42" },
    { offset: 1, color: color + "03" },
  ]);
}
function chart(option, cls = "chart", click) {
  let id = "c" + idx++;
  charts[id] = [option, click];
  const name =
    option.series
      ?.map((s) => s.name)
      .filter(Boolean)
      .join(", ") || "";
  return `<div id="${id}" class="${cls}" ${name ? 'aria-label="' + esc(name) + '"' : ""}></div>`;
}
function plot(a, x, ks, type = "line", click) {
  let keys = ks.split(" "),
    bar = type == "bar";
  return chart(
    {
      legend: {
        show: true,
        top: 4,
        icon: "circle",
        left: 0,
        itemGap: 20,
        itemWidth: 9,
        itemHeight: 9,
        textStyle: { color: "#393a47", fontSize: 12 },
      },
      grid: { top: 57, left: 0, right: 16, bottom: 8, containLabel: true },
      xAxis: {
        type: "category",
        data: a.map((r) =>
          x == "month"
            ? new Date(r[x] + "-02").toLocaleString("en", {
                month: "short",
                year: a.length > 12 ? "2-digit" : undefined,
              })
            : fmt(x, r[x], true),
        ),
        boundaryGap: bar,
        axisLabel: ["channel", "method"].includes(x)
          ? {
              interval: 0,
              formatter: (t) => t.split(" ").join("\n"),
              fontSize: 11,
              lineHeight: 14,
            }
          : { hideOverlap: true, color: "#676874" },
        axisLine: { show: false },
        axisTick: { show: false },
      },
      yAxis: {
        type: "value",
        scale: !bar,
        axisLabel: {
          formatter: (v) => fmt(keys[0], v, true),
          color: "#676874",
        },
        splitLine: { lineStyle: { type: "dashed", color: "#e9eaee" } },
      },
      series: keys.map((k, i) => ({
        type,
        name: metric(k),
        data: a.map((r) => r[k]),
        smooth: 0.29,
        showSymbol: a.length === 1,
        symbol: "circle",
        symbolSize: 7,
        emphasis: { focus: "series" },
        barMaxWidth: 36,
        itemStyle: { borderRadius: bar ? [4, 4, 0, 0] : 0 },
        lineStyle: {
          width: i ? 2.2 : 3,
          type: ["baseline", "baseRevenue"].includes(k) ? [6, 5] : "solid",
        },
        areaStyle: !bar && !i ? { color: wash(palette[0]) } : undefined,
        tooltip: { valueFormatter: (v) => fmt(k, v) },
      })),
    },
    "chart",
    click,
  );
}
const observer = new ResizeObserver((entries) =>
  entries.forEach(({ target }) => echarts.getInstanceByDom(target)?.resize()),
);
new MutationObserver((changes) => {
  for (let change of changes)
    for (let node of change.removedNodes)
      if (node.nodeType == 1 && !node.isConnected) {
        for (let el of [node, ...node.querySelectorAll("[data-table]")]) {
          if (el.dataset?.table && !$(el.dataset.table))
            delete tables[el.dataset.table];
        }
        for (let el of [node, ...node.querySelectorAll("[_echarts_instance_]")])
          if (el.hasAttribute("_echarts_instance_")) {
            if (!document.getElementById(el.id)) delete charts[el.id];
            observer.unobserve(el);
            echarts.dispose(el);
          }
      }
}).observe(document.body, { childList: true, subtree: true });
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
function paint() {
  lucide.createIcons();
  for (let [id, [op, click]] of Object.entries(charts)) {
    let el = $(id);
    if (!el || echarts.getInstanceByDom(el)) continue;
    let ch = echarts.init(el, null, { renderer: "svg" });
    if (
      op.xAxis?.type === "category" &&
      op.xAxis.axisLabel?.formatter &&
      op.xAxis.data.length > 1
    ) {
      op.media = [
        {
          query: { maxWidth: 435 },
          option: {
            xAxis: { axisLabel: { rotate: 32, align: "right", fontSize: 10 } },
          },
        },
      ];
    }
    const axis = (ax) =>
      ax && {
        ...ax,
        axisLabel: {
          color: "#656776",
          fontFamily: "Geist,system-ui",
          ...ax.axisLabel,
        },
        axisLine: { lineStyle: { color: "#DBDDE7" }, ...ax.axisLine },
        axisTick: { show: false, ...ax.axisTick },
        splitLine: {
          lineStyle: { color: "#E9EBF1", type: "dashed" },
          ...ax.splitLine,
        },
      };
    const axes = op.xAxis
      ? { xAxis: axis(op.xAxis), yAxis: axis(op.yAxis) }
      : {};
    ch.setOption({
      animation:
        !reduced.matches &&
        el.className !== "spark" &&
        op.series[0].type !== "map",
      animationDuration: 390,
      animationDurationUpdate: 240,
      animationEasing: "cubicOut",
      color: palette,
      textStyle: { fontFamily: "Geist,system-ui" },
      ...op,
      ...axes,
      tooltip: {
        trigger: "axis",
        confine: true,
        renderMode: "richText",
        padding: 12,
        backgroundColor: "rgba(255,255,255,.98)",
        borderColor: "#EEEFF4",
        borderWidth: 1,
        shadowBlur: 26,
        shadowColor: "rgba(32,38,79,.11)",
        shadowOffsetY: 7,
        textStyle: { color: "#121321", fontSize: 13 },
        axisPointer: { lineStyle: { color: "#999EBA", type: "dashed" } },
        ...op.tooltip,
      },
    });
    if (click) ch.on("click", click);
    observer.observe(el);
  }
}
function resize() {
  setTimeout(paint, 210);
}
function table(data, keys, drill = "", limit = 8) {
  let id = "t" + idx++;
  tables[id] = {
    data,
    keys: keys.split(" "),
    drill,
    limit,
    page: 0,
    hidden: [],
    query: "",
  };
  return `<div data-table="${id}"><div class="tools flex"><input placeholder="Search rows" aria-label="Search rows" oninput="tables['${id}'].query=value;refresh('${id}',0)"><div class=push></div>${btn("Columns", `$('cols${id}').hidden=!$('cols${id}').hidden`, "columns-3")}${btn("CSV", `csv('${id}')`, "download")}</div><div id="cols${id}" hidden>${keys
    .split(" ")
    .map(
      (k) =>
        `<label><input type=checkbox checked onchange="column('${id}','${k}',checked)">${metric(k)}</label>`,
    )
    .join("")}</div><div id="${id}">${bodyTable(id)}</div></div>`;
}
function column(id, k, on) {
  let t = tables[id];
  t.hidden = on ? t.hidden.filter((x) => x != k) : [...t.hidden, k];
  refresh(id, 0);
}
function sortRows(id, k) {
  let t = tables[id];
  t.reverse = t.sort == k ? !t.reverse : false;
  t.sort = k;
  refresh(id, 0);
}
function refresh(id, n) {
  tables[id].page = n;
  $(id).innerHTML = bodyTable(id);
}
function bodyTable(id) {
  let t = tables[id],
    keys = t.keys.filter((k) => !t.hidden.includes(k)),
    a = t.data.filter((r) =>
      t.keys.some((k) =>
        String(r[k]).toLowerCase().includes(t.query.toLowerCase()),
      ),
    );
  if (t.sort)
    a.sort(
      (r, b) =>
        String(r[t.sort]).localeCompare(String(b[t.sort]), "en", {
          numeric: true,
        }) * (t.reverse ? -1 : 1),
    );
  if (t.sort && typeof a[0]?.[t.sort] == "number")
    a.sort((r, b) => (r[t.sort] - b[t.sort]) * (t.reverse ? -1 : 1));
  t.filtered = a;
  let start = t.page * t.limit;
  return `<div class=scroll><table><thead><tr>${keys.map((k) => `<th tabindex="0" aria-sort="${t.sort == k ? (t.reverse ? "descending" : "ascending") : "none"}" onkeydown="if(event.key===\'Enter\')this.click()" onclick="sortRows('${id}','${k}')">${metric(k)} ${t.sort == k ? (t.reverse ? "↓" : "↑") : ""}</th>`).join("")}</tr></thead><tbody>${a
    .slice(start, start + t.limit)
    .map(
      (r, i) =>
        `<tr ${t.drill ? `data-id="${i}" tabindex=0 onkeydown="if(event.key=='Enter')this.click()" onclick="drill('${id}',${start + i})"` : ""}>${keys.map((k) => `<td class="${["roi", "profit"].includes(k) ? (r[k] < 0 ? "neg" : "pos") : ""}" title="${esc(r[k])}">${k == "brand" ? `<span class=dot style="background:${palette[String(r[k]).charCodeAt(0) % 6]}"></span> ` : ""}${fmt(k, r[k])}</td>`).join("")}</tr>`,
    )
    .join(
      "",
    )}</tbody></table></div><div class="flex tools"><small>${a.length ? start + 1 : 0}–${Math.min(start + t.limit, a.length)} of ${a.length}</small><div class=push></div>${start ? btn("Previous", `refresh('${id}',${t.page - 1})`) : ""}${start + t.limit < a.length ? btn("Next", `refresh('${id}',${t.page + 1})`) : ""}</div>`;
}
function drill(id, i) {
  let t = tables[id],
    r = t.filtered[i];
  if (t.drill == "campaign") detail(r.campaign);
  else apply(t.drill, [r[t.drill]]);
}
function download(blob, name) {
  let a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
function csv(id) {
  let t = tables[id],
    keys = t.keys.filter((k) => !t.hidden.includes(k));
  download(
    new Blob([
      [keys, ...t.filtered.map((r) => keys.map((k) => r[k]))]
        .map((row) =>
          row
            .map(
              (x) =>
                '"' +
                (typeof x == "string" && /^[=+@-]/.test(x) ? "'" : "") +
                String(x ?? "").replaceAll('"', '""') +
                '"',
            )
            .join(","),
        )
        .join("\n"),
    ]),
    "PromoPilot.csv",
  );
}

function defaults() {
  return M.label.startsWith("Simulated")
    ? {
        from: "2026-01-01",
        to: "2026-12-31",
        prior: "2025-01-01",
        until: "2025-12-31",
        weight: 0.5,
        window: 14,
      }
    : { weight: 1, window: 14 };
}
async function init(reset = false) {
  editing = null;
  M = await api("meta");
  if (reset || !F) F = defaults();
  $("format").value = localStorage.promoPilotFormat || "Compact";
  chosen = M.scenarios.slice(0, 4).map((x) => x.id);
  config = {};
  planData = null;
  await reload();
}
async function reload() {
  let s = ++seq;
  localStorage.promoPilotFilters = JSON.stringify(F);
  dialog.close();
  planData = null;
  content.textContent = "Reconciling campaign results…";
  let data = await api("view");
  if (s != seq) return;
  D = data;
  document.body.classList.remove("starting");
  content.removeAttribute("role");
  render();
}
const compactRail = matchMedia("(max-width:930px)");
function setRail(fold) {
  document.body.classList.toggle("fold", fold);
  const open = fold;
  $("toggle").setAttribute("aria-expanded", open);
  $("rail").inert = compactRail.matches && !open;
  document.querySelector("main").inert = compactRail.matches && open;
  document.querySelector("header").inert = compactRail.matches && open;
  document.querySelector(".mobile-nav").setAttribute("aria-expanded", open);
  if (compactRail.matches && open)
    $("rail").querySelector("button.active")?.focus();
}
function toggleRail() {
  setRail(!document.body.classList.contains("fold"));
}
compactRail.addEventListener("change", () => setRail(false));
document.addEventListener("keydown", (e) => {
  if (
    e.key === "Escape" &&
    document.body.classList.contains("fold") &&
    !dialog.open
  ) {
    setRail(false);
    (compactRail.matches
      ? document.querySelector(".mobile-nav")
      : $("toggle")
    ).focus();
  }
});
setRail(false);
function go(n) {
  page = n;
  viewTab = 0;
  dialog.close();
  if (document.body.classList.contains("fold")) setRail(false);
  clearTimeout(timer);
  if (n != 9) editing = null;
  render();
  scrollTo(0, 0);
}
const dims =
  "division district category brand sku channel method campaign state".split(
    " ",
  );
function apply(k, v) {
  F[k] = v;
  if (k == "division") delete F.district;
  if (k == "brand" || k == "category") delete F.sku;
  if (k == "category") delete F.brand;
  if (k != "campaign") delete F.campaign;
  reload();
}
function options(k) {
  let a = M.options.filter((r) =>
    (
      ({
        district: ["division"],
        brand: ["category"],
        sku: ["category", "brand"],
        campaign: dims.filter((x) => x != "campaign"),
      })[k] || []
    ).every((x) => !F[x]?.length || F[x].includes(r[x])),
  );
  return [...new Set(a.map((r) => r[k]))].sort();
}
function pick(k) {
  let a = options(k);
  show(
    metric(k),
    `<input class=wide placeholder="Search ${metric(k)}" oninput="document.querySelectorAll('.choices label').forEach(x=>x.hidden=!x.textContent.toLowerCase().includes(value.toLowerCase()))"><div class="actions flex">${btn("Select all", `document.querySelectorAll('.choices label:not([hidden]) input').forEach(x=>x.checked=true)`)}${btn("Clear", `document.querySelectorAll('.choices input').forEach(x=>x.checked=false)`)}</div><div class=choices>${a.map((x) => `<label><input type=checkbox value="${esc(x)}" ${F[k]?.includes(x) ? "checked" : ""}> ${esc(x)} ${["campaign", "sku"].includes(k) ? " · " + esc(M.options.find((r) => r[k] == x)[k == "sku" ? "product" : "name"]) : ""}</label>`).join("")}</div>${btn("Apply filters", `apply('${k}',[...document.querySelectorAll('.choices input:checked')].map(y=>y.value))`, "check", "primary")}`,
  );
}
function filters() {
  show(
    "Filters & assumptions",
    `<h3>Campaign start dates</h3>${fields(...["from", "to", "prior", "until"].map((k, i) => `<label>${["From", "To", "Compare from", "Compare to"][i]}<input type=date id="${k}" value="${F[k] || ""}"></label>`))}<h3>Baseline and attribution</h3>${fields(sel("base", "Counterfactual", ["Matched trend", "Pre-period mean"], F.benchmark ? "Pre-period mean" : "Matched trend"), input("window", "Post window · days", F.window, 1, 28, 1), input("weight", "Loss attribution (%)", F.weight * 100, 0, 100))}<p>Matched trend uses the change at control outlets. Attribution scales estimated substitution and post-period shortfalls.</p>${btn("Apply dates & assumptions", "setDates()", "check", "primary")}<br><h3>Filter campaigns</h3><div class="actions flex">${dims.map((k) => btn(metric(k) + " · " + (F[k]?.length || "All"), `pick('${k}')`, "list-filter")).join("")}</div>${btn("Reset all", "F=defaults();reload()", "rotate-ccw")}`,
  );
}
function setDates() {
  let a = {};
  for (let k of ["from", "to", "prior", "until"]) a[k] = $(k).value;
  if ((a.to && a.from > a.to) || (a.until && a.prior > a.until))
    return alert("Start must precede end");
  Object.assign(F, a, {
    benchmark: $("base").selectedIndex == 1,
    window: num("window"),
    weight: num("weight") / 100,
  });
  reload();
}
function render() {
  if (!D) return;
  charts = {};
  tables = {};
  analysis = {};
  document.body.dataset.page = page;
  document.body.dataset.light = [0, 8].includes(page)
    ? "high"
    : [1, 2, 6, 9].includes(page)
      ? "medium"
      : "low";
  document.title = pages[page] + " · PromoPilot";
  $("export").hidden = !!D.empty;
  $("disclosure").textContent = M.label.startsWith("Simulated")
    ? "Independent prototype using simulated FMCG data."
    : "Independent prototype · " + M.label;
  document.querySelector("nav").innerHTML = pages
    .map(
      (n, i) =>
        (groups[i] ? "<small>" + groups[i] + "</small>" : "") +
        `<button title="${n}" aria-label="${n}" ${page === i ? 'class="active" aria-current="page"' : ""} onclick="go(${i})">${icon(icons[i])}<span>${n}</span></button>`,
    )
    .join("");
  let active = dims.filter((k) => F[k]?.length),
    range =
      F.from == "2026-01-01" && F.to == "2026-12-31"
        ? "Jan – Dec 2026"
        : F.from || F.to
          ? (F.from || "Start") + " – " + (F.to || "End")
          : "All dates";
  const compare =
    F.prior === "2025-01-01" && F.until === "2025-12-31"
      ? "2025"
      : esc([F.prior || "Start", F.until || "End"].join(" – "));
  const eyebrow = [
    "Trade promotion intelligence",
    "Campaign economics",
    "Demand analysis",
    "Portfolio economics",
    "Investment tracking",
    "Route to market",
    "Offer design",
    "Statistical testing",
    "Investment planning",
    "Strategy comparison",
    "Data management",
  ][page];
  $("title").innerHTML =
    `<div class="eyebrow">${eyebrow}</div><h1>${pages[page]}</h1>
    <div class="sub meta"><span class=chip>${esc(M.label)}</span><span>${D.rows?.length || 0} campaigns</span>${page !== 10 && (F.prior || F.until) ? "<span>vs " + compare + "</span>" : ""}</div>`;
  $("filters").innerHTML =
    page == 10
      ? ""
      : `<div class=flex>${btn(range + " " + icon("chevron-down"), "filters()", "calendar-days")}${["division", "brand", "channel", "method"].map((k, i) => btn((F[k]?.length ? esc(F[k][0]) + (F[k].length > 1 ? " +" + (F[k].length - 1) : "") : ["All divisions", "All brands", "All channels", "All mechanisms"][i]) + " " + icon("chevron-down"), `pick('${k}')`)).join("")}${btn("Filters" + (active.length ? " (" + active.length + ")" : ""), "filters()", "sliders-horizontal")}${active.length ? btn("Reset", "F=defaults();reload()", "rotate-ccw") : ""}</div>${active.length ? "<p>" + active.map((k) => metric(k) + " · " + F[k].map(esc).join(", ")).join(" / ") + "</p>" : ""}`;
  content.innerHTML =
    page != 10 && D.empty
      ? panel(
          "No matching campaigns",
          "<p>Clear filters or load the seven related tables with treatment and control observations.</p>" +
            btn("Data Workspace", "go(10)"),
        )
      : [
          overview,
          promotionPerformance,
          demand,
          pricing,
          spending,
          channelsPage,
          retail,
          experiments,
          optimizer,
          scenarios,
          workspace,
        ][page]();
  if (page != 10 && !D.empty)
    content.insertAdjacentHTML(
      "beforeend",
      `<p class=sub>${F.benchmark ? "Pre-period mean" : "Matched control trend"} · ${F.window}-day post window · ${F.weight * 100}% loss attribution · ROI uses incremental profit ÷ economic investment.</p>`,
    );
  if ($("trendType"))
    $("trendType").setAttribute("aria-label", "Sales measure");
  if ($("channelMetric"))
    $("channelMetric").setAttribute("aria-label", "Channel measure");
  paint();
}
function exportsMenu() {
  show(
    "Export report",
    `<p>${esc(M.label)} · ${D.rows.length} campaigns. Includes active filters, current plan and selected scenarios.</p><div class="stack actions">${["xlsx", "pdf", "pptx"].map((x, i) => btn(["Excel workbook", "Executive PDF", "Editable PowerPoint"][i], `exportFile('${x}',this)`, "download")).join("")}</div>`,
  );
}
const selected = () =>
  M.scenarios
    .filter((x) => chosen.includes(x.id))
    .map((x) => ({ ...x.plan.result, strategy: x.name }));
async function exportFile(format, b) {
  b.disabled = true;
  try {
    download(
      await api("export", {
        format,
        plan: planData,
        config,
        scenarios: selected(),
        context: analysis,
        assumptions: M.scenarios
          .filter((x) => chosen.includes(x.id))
          .map((x) => [x.name, x.config, x.filters]),
      }),
      "PromoPilot." + format,
    );
  } finally {
    b.disabled = false;
  }
}
function analyst() {
  const scope = focusId
    ? "Campaign " + esc(focusId)
    : esc(pages[page]) + " · " + (D.rows?.length || 0) + " campaigns";
  const prompts = [
    "Why did revenue grow but profit fall?",
    "Highest profit mechanism",
    "Minimum uplift to break even",
    "Cannibalisation loss",
    "Most responsive channel",
    "Explain optimizer",
    "Which scenario?",
    "Forecast limitations",
  ];
  show(
    "PromoPilot Analyst",
    `
 <div class="analystIntro"><span class=orb aria-hidden=true></span><div class="eyebrow">Commercial analysis</div><h3>Ask about your results</h3><div class=sub>${scope}</div></div>
 <div class=promptBox><textarea id=question rows=2 aria-label="Question" placeholder="What would you like to understand?" onkeydown="if(event.key==='Enter'&&!event.shiftKey){event.preventDefault(); ask()}"></textarea>
 <div class=bar>${M.ai ? "<label><input type=checkbox id=online> Send this question and selected business results to the configured AI provider</label>" : "<small>Offline · Rule-based insights</small>"}${btn("Ask Analyst", "ask()", "arrow-up", "primary")}</div></div>
 <div id=answer aria-live=polite></div>
 <div class=suggestions><h3>Suggested questions</h3>${prompts.map((t) => btn(t + icon("arrow-up-right"), `$('question').value='${t}';ask()`)).join("")}</div>`,
    "analyst",
  );
  $("question").focus({ preventScroll: true });
}
let questionId = 0;
async function ask() {
  let a = $("answer"),
    id = ++questionId,
    question = $("question").value;
  a.textContent = "Checking evidence…";
  const source =
    esc(M.label) +
    " · " +
    (focusId ? esc(focusId) : esc(pages[page])) +
    " · " +
    esc([F.from || "Start", F.to || "End"].join(" – "));
  try {
    let r = await api("analyst", {
      question,
      online: $("online")?.checked,
      filters: focusId ? { ...F, campaign: [focusId] } : F,
      plan: planData,
      scenarios: selected(),
      context: analysis,
    });
    if (id !== questionId || !a.isConnected) return;
    const response = esc(r.text).replace(
      /(?:BDT\s*|৳\s*)?[−-]?\d[\d,]*(?:\.\d+)?(?:%|[KMB]\b)?/g,
      "<strong>$&</strong>",
    );
    a.innerHTML = `<article class=note><small>${esc(r.mode)}</small><h3>${esc(question)}</h3><div>${response}</div><footer>${source}</footer></article>`;
  } catch (e) {
    if (id === questionId) a.textContent = e.message;
  }
}
