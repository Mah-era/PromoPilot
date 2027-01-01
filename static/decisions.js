function responsePlot(r, k, rate) {
  let html = plot(r.curve, "ratePct", k),
    op = charts["c" + (idx - 1)][0];
  op.series[0].markLine = {
    symbol: "none",
    label: { position: "insideEndTop", formatter: "{b}" },
    data: [
      { name: "Current", xAxis: String(rate), lineStyle: { color: "#003049" } },
      ...(r.best
        ? [
            {
              name: "Best",
              xAxis: String(r.best.ratePct),
              lineStyle: { color: "#248a3d" },
            },
          ]
        : []),
    ],
  };
  return html;
}
function confidencePlot(r) {
  let a = r.interval;
  return chart(
    {
      grid: { top: 16, bottom: 28, left: 42, right: 42 },
      xAxis: {
        type: "value",
        scale: true,
        axisLabel: {
          hideOverlap: true,
          formatter: (v) =>
            v.toLocaleString("en", { maximumFractionDigits: 4 }),
        },
        min: Math.min(a[0], 0) - 0.1 * (a[1] - a[0]),
        max: Math.max(a[1], 0) + 0.1 * (a[1] - a[0]),
      },
      yAxis: { show: false, min: -1, max: 1 },
      tooltip: {
        trigger: "item",
        formatter: (p) => p.seriesName + " · " + p.value[0].toFixed(4),
      },
      series: [
        {
          type: "line",
          name: "Confidence limit",
          lineStyle: { width: 4 },
          symbol: "rect",
          symbolSize: [3, 20],
          data: a.map((x) => [x, 0]),
          markLine: { silent: true, symbol: "none", data: [{ xAxis: 0 }] },
        },
        {
          name: "Difference",
          type: "scatter",
          symbolSize: 15,
          data: [[r.difference, 0]],
        },
      ],
    },
    "ring",
  );
}
function retail() {
  setTimeout(runIncentive, 0);
  return grid(
    panel(
      "Design an incentive",
      fields(
        input("rate", "Rate (%)", 4, 0, 20, 0.25),
        input("fixed", "Fixed per qualifier", 100),
        input("threshold", "Threshold (units)", 1200),
        input("shops", "Eligible retailers", 200, 1, 1e6, 1),
        input("days", "Duration (days)", 14, 1, 365, 1),
        input("budget", "Available BDT", 1000000),
        sel("basis", "Payout basis", [
          "All qualifying units",
          "Incremental only",
        ]),
      ) +
        btn("Calculate", "runIncentive()", "calculator", "primary") +
        note(
          "Assumed participation saturates with effective reward. Qualification depends on expected sales relative to the threshold. Grid search uses 0.25 percentage point steps.",
        ),
      4,
    ),
    panel("Profit-maximizing incentive", "<div id=incentive></div>", 8),
  );
}
async function runIncentive() {
  let el = $("incentive");
  if (!el) return;
  let config = Object.fromEntries(
    ["rate", "fixed", "threshold", "shops", "days", "budget"].map((k) => [
      k,
      num(k),
    ]),
  );
  config.incremental = !!$("basis").selectedIndex;
  let r = await api("incentive", { config });
  if (!el.isConnected) return;
  analysis.incentive = { config, best: r.best };
  let current = r.curve.find((x) => x.ratePct == config.rate);
  el.innerHTML =
    (r.best
      ? cards(r.best, "ratePct profit payout roi")
      : note("No feasible payout. Reduce the fixed amount.")) +
    (current.payout > config.budget
      ? note("Current offer exceeds budget.")
      : "") +
    table(
      [
        { design: "Current", ...current },
        ...(r.best ? [{ design: "Recommended", ...r.best }] : []),
      ],
      "design ratePct participants payout units revenue contribution profit roi",
    ) +
    responsePlot(r, "profit", config.rate) +
    responsePlot(r, "participants", config.rate);
  paint();
}
function experiments() {
  setTimeout(runExperiment, 0);
  return grid(
    panel(
      "Outlet experiment",
      fields(
        sel(
          "ex",
          "Campaign",
          D.rows.map((r) => r.campaign + " · " + r.name),
          null,
          "runExperiment()",
        ),
        sel(
          "kind",
          "Test",
          ["Welch", "Paired", "Trial"],
          null,
          "runExperiment()",
        ),
        sel(
          "confidence",
          "Confidence (%)",
          [90, 95, 99],
          95,
          "runExperiment()",
        ),
        input("effect", "Target standardized effect", 0.5, 0.01, 5),
        input("multiple", "Comparisons", 1, 1, 5000, 1),
      ) + btn("Calculate power", "runExperiment()", "calculator", "primary"),
      4,
    ),
    panel("Treatment vs control", "<div id=experiment></div>", 8),
  );
}
async function runExperiment() {
  let el = $("experiment");
  if (!el) return;
  let x = D.rows[$("ex").selectedIndex],
    config = {
      campaign: x.campaign,
      kind: $("kind").value,
      confidence: num("confidence"),
      effect: num("effect"),
      multiple: num("multiple"),
    };
  let r = await api("experiment", { config });
  if (!el.isConnected) return;
  analysis.experiment = { config, ...r };
  if (r.warning) {
    el.innerHTML = note(r.warning);
    return;
  }
  let mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
  r.treatmentMean = mean(r.treatment);
  r.controlMean = mean(r.control);
  let paired = config.kind == "Paired";
  el.innerHTML =
    note(
      (r.significant
        ? "Statistically significant difference."
        : "Inconclusive difference. This does not establish equality.") +
        " " +
        (x.profit < 0
          ? "The campaign lost money."
          : "The campaign covered its estimated costs.") +
        " " +
        (paired
          ? "Control here means the same outlets before intervention."
          : "") +
        " " +
        (r.power < 0.8 ? "Power is below 80%." : ""),
    ) +
    cards(
      r,
      "treatmentMean controlMean difference relative p effect power requiredN mde profit".replace(
        " profit",
        "",
      ),
    ) +
    `<h3>Adjusted interval · ${r.interval.map((v) => v.toFixed(3)).join(" to ")}</h3>` +
    confidencePlot(r) +
    `<h3>Sorted outlet outcomes · ${r.treatment.length} treatment / ${r.control.length} control</h3>` +
    plot(
      [...Array(Math.max(r.treatment.length, r.control.length))].map(
        (_, i) => ({
          rank: i + 1,
          treatment: [...r.treatment].sort((a, b) => a - b)[i],
          control: [...r.control].sort((a, b) => a - b)[i],
        }),
      ),
      "rank",
      "treatment control",
      "bar",
    ) +
    note(
      "Independent outlets for Welch or trial proportions. Paired comparisons use within-outlet changes. Binary outcomes use a pooled z test and Newcombe interval. Small binary samples need caution. Bonferroni adjusts the confidence level. Power and required outlets per arm use a balanced standardized approximation at 80% target power. Uploaded assignment may be observational.",
    );
  paint();
}
const objectives = {
  profit: "Maximize incremental profit",
  units: "Maximize sales volume",
  households: "Increase market penetration",
  adoption: "Accelerate new product adoption",
  clearance: "Clear slow-moving inventory",
};
let limits = [],
  editing = null,
  timer,
  runId = 0;
function budgetControl(value) {
  const top = Math.max(1e6, value * 2);
  return `<label class="amount">Available budget · BDT
   <span><span aria-hidden="true">৳</span><input type="number" id="budget" step="any" value="${esc(value)}" min="0" aria-label="Available budget in BDT" oninput="syncBudget()" onblur="syncBudget()">
   <output aria-hidden="true" id="amountDisplay"></output>${icon("pencil")}</span></label>
   <input id="budgetRange" aria-label="Adjust available budget" type=range min=0 max="${top}" value="${value}" step="${Math.max(1, Math.round(top / 400))}" oninput="$('budget').value=value;syncBudget()">
   <div class="bar scale"><small>৳0</small><small id=cap>${fmt("budget", top, true)}</small></div>`;
}
function syncBudget() {
  const slider = $("budgetRange"),
    field = $("budget"),
    amount = $("amountDisplay");
  const v = field.valueAsNumber;
  if (!isFinite(v)) {
    amount.value = "";
    return;
  }
  amount.value = v.toLocaleString("en-US", { maximumFractionDigits: 12 });
  amount.parentElement.style.setProperty(
    "--size",
    Math.max(8, amount.value.length),
  );
  if (v > Number(slider.max)) {
    slider.max = v * 2;
    slider.step = Math.max(1, Math.round(v / 200));
    $("cap").textContent = fmt("budget", Number(slider.max), true);
  }
  slider.value = v;
  slider.style.setProperty("--fill", (slider.value / slider.max) * 100 + "%");
}
function editor(lab) {
  limits = structuredClone(config.limits || []);
  let keys = [
      "maxDepth",
      "roi",
      "margin",
      "retailers",
      "minimum",
      "activation",
    ],
    names = [
      "Maximum discount (%)",
      "ROI floor (%)",
      "Margin floor (%)",
      "Retailer cap",
      "Minimum BDT",
      "Activation cost (% of model)",
    ];
  let params = [
    "discount",
    "duration",
    "rate",
    "response",
    "substitution",
    "postLoss",
    "cost",
  ];
  return `<div id=editor>${budgetControl(config.budget ?? D.rows[0]?.budget ?? 10000000)}
 <label class=objective>Primary objective<span>${icon("target")}<select id=objective>${Object.entries(
   objectives,
 )
   .map(
     ([k, v]) =>
       `<option value="${k}" ${config.objective == k ? "selected" : ""}>${v}</option>`,
   )
   .join("")}</select></span></label>
 <div class="actions flex">${btn(lab ? "Recalculate" : "Optimize Budget", "optimizeNow()", "wand-sparkles", "primary run")}${btn("Defaults", "config={};planData=null;render()", "rotate-ccw")}</div>
 <p>Filters set the products, markets and mechanisms eligible for funding.</p>
 <details><summary>Allocation limits · BDT</summary><div id=limits></div>${btn("Add limit", 'limits.push({key:"method"});drawLimits();invalidatePlan()', "plus")}</details>
 <details><summary>Commercial constraints</summary>${fields(...keys.map((k, i) => input(k, names[i], config[k] ?? (k == "minimum" ? D.rows[0]?.minimumSpend : ""), ["roi", "margin"].includes(k) ? -10000 : 0, k == "maxDepth" ? 100 : 1e10)))}<label><input type=checkbox id=full ${config.full ? "checked" : ""}> Require full spend</label><label><input type=checkbox id=availability ${config.availability === false ? "" : "checked"}> Respect available units</label><p>Blank limits are off. Distinct offers in a district and channel share an audience and are mutually exclusive.</p><label>Exclude campaign IDs<input id=exclude value="${esc(config.exclude?.join(",") || "")}"></label><label>Exclusive group · comma-separated IDs<input id=exclusive value="${esc(config.exclusive?.[0]?.join(",") || "")}"></label></details>
 <details ${lab ? "open" : ""}><summary>Scenario assumptions</summary><p>Blank uses each historical offer. Relative factors default to 100%.</p>${fields(...params.map((k, i) => input(k, ["Discount (%)", "Duration · days", "Incentive (%)", "Response (%)", "Substitution (%)", "Post loss (%)", "Unit cost (%)"][i], config[k] ?? (i > 2 ? 100 : ""), k == "duration" ? 1 : 0, i < 3 ? 100 : 500)))}</details>
 <details><summary>Manual comparison · shares (%)</summary><label><input id=manualOnly type=checkbox ${config.manualOnly ? "checked" : ""}> Enforce shares in solution</label>${fields(...methods.map((m, i) => input("m" + i, m, config.manual?.[m] ?? 20, 0, 100)))}</details>
 </div>`;
}
function previewMix() {
  return `<div class="priorMix"><div class="eyebrow">Before optimization</div><h2>Historical allocation</h2><p>${D.rows.length} selected campaigns across ${D.groups.method.length} mechanisms</p>
 ${ring(D.groups.method)}
 ${cards(D.total, "profit roi units")}
 <div class=note>Optimize to compare projected results with historical, equal and manual spending.</div></div>`;
}
function invalidatePlan() {
  $("planDetails").replaceChildren();
  planData = null;
  runId++;
  $("results").innerHTML = note("Recalculate after editing constraints.");
}
function drawLimits() {
  $("limits").innerHTML = limits
    .map(
      (x, i) =>
        `<div class=stack>${sel("key" + i, "Group", ["method", "brand", "channel", "division", "district", "sku", "category", "campaign"], x.key, `limits[${i}]={key:value};drawLimits();invalidatePlan()`)}${sel("val" + i, "Selection", options(x.key), x.value, `limits[${i}].value=value`)}${fields(input("min" + i, "Minimum", x.min, 0, 1e10, "any", `limits[${i}].min=+value`), input("max" + i, "Maximum", x.max, 0, 1e10, "any", `limits[${i}].max=+value`))}${btn("Remove", `limits.splice(${i},1);drawLimits();invalidatePlan()`, "trash-2")}</div>`,
    )
    .join("");
}
function readConfig() {
  let c = {
    manualOnly: $("manualOnly").checked,
    budget: num("budget"),
    objective: $("objective").value,
    full: $("full").checked,
    availability: $("availability").checked,
    manual: Object.fromEntries(methods.map((m, i) => [m, num("m" + i)])),
    limits: limits.map((x, i) => ({
      key: x.key,
      value: $("val" + i).value,
      ...($("min" + i).value ? { min: num("min" + i) } : {}),
      ...($("max" + i).value ? { max: num("max" + i) } : {}),
    })),
  };
  for (let k of [
    "maxDepth",
    "roi",
    "margin",
    "retailers",
    "minimum",
    "activation",
    "discount",
    "duration",
    "rate",
    "response",
    "substitution",
    "postLoss",
    "cost",
  ])
    if ($(k).value) c[k] = num(k);
  for (let k of ["exclude", "exclusive"])
    if ($(k).value) {
      let ids = $(k)
        .value.split(",")
        .map((s) => s.trim());
      if (ids.some((x) => !D.rows.some((r) => r.campaign == x)))
        throw Error("Unknown campaign in " + k);
      c[k] = k == "exclusive" ? [ids] : ids;
    }
  if (Math.abs(Object.values(c.manual).reduce((x, y) => x + y) - 100) > 0.001)
    throw Error("Manual shares must total 100%.");
  return c;
}
function optimizer(lab = false) {
  setTimeout(() => {
    if (!$("editor")) return;
    drawLimits();
    syncBudget();
    $("editor").oninput = () => {
      runId++;
      planData = null;
      $("planDetails").replaceChildren();
      if (!$("results").querySelector(".priorMix")) {
        $("results").innerHTML = previewMix();
        paint();
      }
      clearTimeout(timer);
      if (lab) timer = setTimeout(optimizeNow, 450);
    };
    if (planData) results();
  }, 0);
  return `<div class="planner"><section>${lab ? "<h2>Scenario inputs</h2>" : ""}${editor(lab)}</section><section><div id=results aria-live=polite>${previewMix()}</div></section></div><section id="planDetails"></section>`;
}
let busyPlan = 0;
async function optimizeNow() {
  if (!$("results")) return;
  let n = ++runId,
    el = $("results");
  planData = null;
  try {
    $("planDetails").replaceChildren();
    config = readConfig();
    busyPlan = n;
    document.body.classList.add("solving");
    el.setAttribute("aria-busy", "true");
    el.innerHTML =
      '<div class="solvingMessage"><span class=orb></span>Solving the investment and activation constraints…</div>';
    let p = await api("plan", { config });
    if (n != runId || !el.isConnected) return;
    planData = p;
    results();
    if (page === 8 && compactRail.matches)
      el.scrollIntoView({
        block: "start",
        behavior: reduced.matches ? "instant" : "smooth",
      });
  } catch (e) {
    if (n === runId && el.isConnected) el.innerHTML = note(esc(e.message));
  } finally {
    if (n === busyPlan) {
      document.body.classList.remove("solving");
      el.removeAttribute("aria-busy");
    }
  }
}
function shifts(a) {
  let x = a
    .map((v) => ({ ...v, shift: v.spend - v.Historical }))
    .sort((x, y) => y.shift - x.shift);
  return table(x, "method Historical spend shift profit roi");
}
function results() {
  let p = planData,
    r = p.result,
    el = $("results");
  if (!r) {
    el.innerHTML = note(esc(p.status + " · " + p.reason));
    return;
  }
  let group = allocation("method"),
    up = group.sort(
      (a, b) => b.spend - b.Historical - (a.spend - a.Historical),
    );
  el.innerHTML = `<div class="impact"><div class=bar><div><div class=eyebrow>Recommended allocation</div><h2>${esc(p.status)} <small>· gap ${fmt("roi", p.gap)}</small></h2></div>${btn("Save as Scenario", "savePlan()", "bookmark")}</div>
    <p>Forecast · ${objectives[p.objective]}</p>
    ${cards(r, "profit roi")}
    ${cards(r, "spend unallocated units " + (["profit", "units"].includes(p.objective) ? "revenue" : p.objective))}
    ${ring(group)}</div>`;
  $("planDetails").innerHTML =
    `<h2>Change from historical allocation</h2>` +
    shifts(group) +
    note(
      `Largest shift vs history · ${esc(up[0].method)} ${fmt("spend", up[0].spend - up[0].Historical)}. ${esc(up.at(-1).method)} ${fmt("spend", up.at(-1).spend - up.at(-1).Historical)}. Binding limits · ${esc(p.binding.join(", ") || "none at portfolio level")}. ${r.unallocated > 0.01 ? "Residual funding has no required objective gain under these limits." : ""}`,
    ) +
    `<div class="actions flex">${btn("Compare strategies", `$('compare').scrollIntoView()`, "columns-2")}${btn("Explain with AI", "analyst()", "sparkles")}${btn("Export", "exportsMenu()", "download")}</div>` +
    sel(
      "group",
      "Group opportunities by",
      [
        "method",
        "brand",
        "category",
        "division",
        "district",
        "channel",
        "sku",
        "campaign",
      ],
      "method",
      "allocationTable()",
    ) +
    "<div id=allocation></div><h3 id=compare>Strategy comparison</h3>" +
    table(
      p.comparison,
      "strategy feasible spend profit roi units revenue contribution cannibalisation dip households adoption clearance improvement profitDelta",
    ) +
    `<p>Improvement and profit delta show optimized less comparator. Comparators preserve mechanism shares using the largest past offer per audience. Infeasible rows show capped illustrative amounts. Active limits · ${esc(p.active.join(", "))}.</p><h3>Profit sensitivity · demand response (%)</h3>` +
    plot(p.sensitivity, "responsePct", "profit") +
    note(
      "Using up to the 300 latest eligible campaigns. Assumed diminishing returns of 62%, 38% and 18% of historical lift in successive funding tranches. Marginal shows the first tranche profit per taka before activation. Audience counts use channel conversion assumptions. Stress cases are not statistical confidence intervals.",
    );
  allocationTable();
  paint();
}
function allocation(k) {
  let a = planData.allocation;
  if (k == "campaign") return a;
  return [...new Set(a.map((x) => x[k]))].map((v) => {
    let b = a.filter((x) => x[k] == v),
      row = { [k]: v };
    for (let key of [
      "spend",
      "profit",
      "Historical",
      "units",
      "households",
      "adoption",
      "clearance",
    ])
      row[key] = b.reduce((s, x) => s + x[key], 0);
    row.roi = row.spend ? row.profit / row.spend : null;
    return row;
  });
}
function allocationTable() {
  let k = $("group").value;
  $("allocation").innerHTML = table(
    allocation(k).sort((a, b) => b.spend - a.spend),
    k +
      " spend Historical profit roi units households adoption clearance" +
      (k == "campaign"
        ? " method sku district channel duration marginal lastMarginal rejected"
        : ""),
    k == "campaign" ? k : "",
  );
  paint();
}
async function savePlan() {
  let name = prompt(
    "Scenario name",
    M.scenarios.find((x) => x.id == editing)?.name ||
      objectives[planData.objective],
  );
  if (!name?.trim()) return;
  M.scenarios = await api("save", {
    id: page == 9 ? editing : null,
    name,
    snapshot: { filters: F, config, plan: planData },
  });
  chosen = [...new Set([M.scenarios[0].id, ...chosen])].slice(0, 4);
  editing = null;
  toast("Saved to Scenario Lab");
  if (page == 9) render();
}
async function library(i, op) {
  let x = M.scenarios[i];
  if (op == "edit") {
    editing = x.id;
    config = structuredClone(x.config);
    F = structuredClone(x.filters);
    await reload();
    planData = x.plan;
    render();
    return;
  }
  if (op == "delete") {
    if (!confirm("Delete " + x.name + "?")) return;
    M.scenarios = await api("delete", { id: x.id });
  } else {
    let name = prompt("Scenario name", x.name + (op == "copy" ? " copy" : ""));
    if (!name) return;
    M.scenarios = await api("save", {
      id: op == "copy" ? null : x.id,
      name,
      snapshot: { filters: x.filters, config: x.config, plan: x.plan },
    });
  }
  chosen = M.scenarios.slice(0, 4).map((x) => x.id);
  render();
}
function choose(id, on) {
  if (on && chosen.length >= 4) {
    toast("Compare up to four strategies");
    render();
    return;
  }
  chosen = on ? [...chosen, id] : chosen.filter((x) => x != id);
  render();
}
function savedDetails(x) {
  const k = x.config,
    f = x.filters,
    r = x.plan.result;
  const scope = dims
    .filter((d) => f[d]?.length)
    .map((d) => metric(d) + " · " + f[d].join(", "))
    .join(" / ");
  let a = [
    "discount",
    "duration",
    "rate",
    "response",
    "substitution",
    "postLoss",
    "cost",
    "activation",
  ].map((v, i) => ({
    assumption: [
      "Discount",
      "Duration",
      "Incentive",
      "Response",
      "Substitution",
      "Post loss",
      "Unit cost",
      "Activation",
    ][i],
    original: i < 3 ? "Historical per offer" : "100%",
    selected:
      k[v] == null ? "Unchanged" : k[v] + (v == "duration" ? " days" : "%"),
  }));
  return (
    "<p>" +
    esc([f.from || "Start", f.to || "End", scope].join(" / ")) +
    "</p>" +
    table(a, "assumption original selected") +
    waterfall({
      ...r,
      expenses: r.contribution - r.profit - r.dip - r.cannibalisation,
    })
  );
}
function scenarios() {
  let a = M.scenarios.filter((x) => chosen.includes(x.id)),
    best = [...a].sort(
      (x, y) => y.plan.result.profit - x.plan.result.profit,
    )[0];
  return (
    grid(
      panel(
        "Scenario library",
        M.scenarios
          .map(
            (x, i) =>
              `<div class="bar actions"><label><input type=checkbox ${chosen.includes(x.id) ? "checked" : ""} onchange="choose('${x.id}',checked)"> <b>${esc(x.name)}</b> · ${fmt("budget", x.config.budget)} · ${esc(x.plan.objective)}</label><div class=flex>${["edit", "copy", "rename", "delete"].map((o) => btn(metric(o), `library(${i},'${o}')`)).join("")}</div></div>`,
          )
          .join("") ||
          "<p>Save plans to compare up to four strategies, their profit sensitivity and break-even response.</p>",
        12,
        btn(
          "New scenario",
          "editing=null;config={};planData=null;render()",
          "plus",
        ),
      ),
      best
        ? panel(
            "Highest projected profit · " + esc(best.name),
            table(
              a.map((x) => ({
                ...x.plan.result,
                breakResponse: x.plan.breakResponse,
                budget: x.config.budget,
                strategy: x.name,
              })),
              "strategy budget spend profit roi units revenue cannibalisation dip breakResponse",
            ) +
              plot(
                a[0].plan.sensitivity.map((x, i) =>
                  Object.fromEntries([
                    ["responsePct", x.responsePct],
                    ...a.map((y, j) => [
                      "plan" + (j + 1),
                      y.plan.sensitivity[i].profit,
                    ]),
                  ]),
                ),
                "responsePct",
                a.map((_, i) => "plan" + (i + 1)).join(" "),
              ) +
              "<p>Profit vs response (%) · " +
              a
                .map((x, i) => "Plan " + (i + 1) + " = " + esc(x.name))
                .join(" / ") +
              "</p>" +
              a
                .map(
                  (x) =>
                    `<details><summary>${esc(x.name)} · saved scope and overrides</summary>${savedDetails(x)}</details>`,
                )
                .join(""),
          )
        : "",
    ) + optimizer(true)
  );
}

let previewData;
function fileLibrary() {
  const folders = new Map();
  for (const path of M.files) {
    const dir = path.includes("/") ? path.split("/")[0] : "Other files";
    if (!folders.has(dir)) folders.set(dir, []);
    folders.get(dir).push(path);
  }
  return [...folders]
    .map(([dir, files], i) => {
      const name = dir.replace(/^\d+_/, "").replaceAll("_", " ");
      const links = files
        .map(
          (f) =>
            `<a download href="test_files/${esc(f.split("/").map(encodeURIComponent).join("/"))}">${icon("file-spreadsheet")}<span>${esc(f.split("/").at(-1))}</span>${icon("download")}</a>`,
        )
        .join("");
      return `<details class="library" ${i === 0 ? "open" : ""}><summary>${esc(name.charAt(0).toUpperCase() + name.slice(1))} <small>${files.length}</small></summary>${links}</details>`;
    })
    .join("");
}
function workspace() {
  return grid(
    panel(
      "Active dataset · " + esc(M.label),
      cards(
        { transactions: M.count, ...M.counts, brands: M.brands },
        "transactions products brands promotions geography outlets",
      ) +
        "<p>" +
        (M.options.length
          ? M.options.map((x) => x.start).sort()[0] +
            " – " +
            M.options
              .map((x) => x.start)
              .sort()
              .at(-1) +
            " · Campaign reporting available. Statistical models check sample size separately."
          : "Campaign analytics unavailable. Load the complete panel including promotions, assignments, sales and controls.") +
        "</p>" +
        fields(input("seed", "Simulation seed", 73, 0, 1e8, 1)) +
        `<div class=flex>${btn("Generate full dataset", 'activate("generate")', "refresh-cw")}${btn("Restore demonstration data", 'activate("restore")', "undo-2")}</div>`,
    ),
    panel(
      "Import data",
      `<p>Choose one workbook or related CSV files together. Bulk sales accept CSV.GZ with a supporting workbook. Confirm only after validation.</p><label class=drop>${icon("cloud-upload")}<span>Drop files here or browse</span><small>Excel · CSV · compressed CSV</small><input aria-label="Import data files" type=file multiple id=upload accept=".xlsx,.csv,.gz" onchange="$('fileList').textContent=Array.from(files,f=>f.name).join(', ')"></label><p id=fileList aria-live=polite></p><div class=actions>${btn("Preview & validate", "preview()", "upload", "primary")}</div><div id=preview></div>`,
    ),
    panel("Templates and test datasets", fileLibrary(), 8),
    panel(
      "Import history",
      M.history.map((x) => "<p>" + esc(x) + "</p>").join("") ||
        "<p>No imports yet.</p>",
      4,
    ),
  );
}
async function preview(remap = false) {
  let form = new FormData();
  if (!$("upload").files.length) return toast("Choose files first");
  for (let f of $("upload").files) form.append("files", f);
  if (remap)
    form.append(
      "mapping",
      JSON.stringify(
        Object.fromEntries(
          [...document.querySelectorAll("[data-field]")]
            .filter((x) => x.value)
            .map((x) => [x.dataset.field, x.value]),
        ),
      ),
    );
  let el = $("preview");
  el.textContent = "Validating tables and reconciling spend…";
  try {
    let r = (previewData = await api("preview", form)),
      keys = [...new Set(Object.values(M.schema).flat())];
    el.innerHTML =
      cards(r, "total valid invalid warningRows") +
      note(
        esc([...r.errors, ...r.warnings].join(" / ") || "Validation passed"),
      ) +
      (r.errors.length
        ? btn(
            "Download errors",
            `download(new Blob([previewData.errors.join('\\n')]),'errors.txt')`,
          )
        : btn(
            "Confirm replacement",
            'activate("confirm")',
            "check",
            "primary",
          )) +
      "<details><summary>Column mapping</summary>" +
      fields(
        ...[
          ...new Set(Object.values(r.types).flatMap((x) => Object.keys(x))),
        ].map(
          (x) =>
            `<label>${esc(x)}<select data-field="${esc(x)}">${opts(["", ...keys], x)}</select></label>`,
        ),
      ) +
      btn("Revalidate", "preview(true)") +
      "</details>" +
      Object.entries(r.sample)
        .map(
          ([k, a]) =>
            `<details><summary>${esc(k)}</summary><p>${esc(JSON.stringify(r.types[k]))}</p>${
              a.length
                ? table(
                    a,
                    Object.keys(a[0])
                      .filter((x) => /^\w+$/.test(x))
                      .join(" "),
                  )
                : ""
            }</details>`,
        )
        .join("");
    paint();
  } catch (e) {
    el.textContent = e.message;
  }
}
async function activate(op) {
  if (
    !confirm(
      "Switch the active dataset? Saved scenarios stay linked to their original dataset.",
    )
  )
    return;
  let data =
    op == "confirm"
      ? { name: $("upload").files[0].name, token: previewData.token }
      : op == "generate"
        ? { seed: num("seed") }
        : {};
  content.textContent = "Preparing the dataset…";
  await api(op, data);
  await init(true);
  go(0);
}
fetch("static/map.json")
  .then((x) => x.json())
  .then((g) => {
    echarts.registerMap("Bangladesh", g);
    init();
  });
