function mechanismColor(name, i) {
  const order = [4, 0, 3, 1, 2],
    index = methods.indexOf(name);
  return ["#003049", "#c1111f", "#669bbc", "#790000", "#fdf1d5"][
    index === -1 ? i % 5 : order[index]
  ];
}
function ring(a, k = "spend") {
  let sum = a.reduce((v, x) => v + x[k], 0);
  return (
    '<div class="allocationMix">' +
    chart(
      {
        tooltip: { trigger: "item", valueFormatter: (v) => fmt(k, v) },
        title: {
          text: fmt(k, sum, true),
          subtext: "Investment",
          left: "center",
          top: "37%",
          textStyle: { fontSize: 19, fontWeight: 600, color: "#090909" },
          subtextStyle: { fontSize: 12 },
        },
        series: [
          {
            type: "pie",
            radius: ["70%", "91%"],
            itemStyle: { borderRadius: 4 },
            padAngle: 2,
            label: { show: false },
            data: a.map((r, i) => ({
              name: r.method,
              value: r[k],
              itemStyle: { color: mechanismColor(r.method, i) },
            })),
          },
        ],
      },
      "ring",
      (p) => apply("method", [p.name]),
    ) +
    "<div>" +
    a
      .map(
        (r, i) =>
          `<div class=legend><span class=dot style="background:${mechanismColor(r.method, i)}"></span>${esc(r.method)}<b>${fmt(k, r[k], true)}</b><span style="width:42px;text-align:right" class=sub>${sum ? ((100 * r[k]) / sum).toFixed(0) + "%" : "—"}</span></div>`,
      )
      .join("") +
    "</div></div>"
  );
}
function waterfall(x) {
  let labels = [
      "Contribution",
      "Expenses",
      "Substitution",
      "Post dip",
      "Profit",
    ],
    a = [x.contribution, -x.expenses, -x.cannibalisation, -x.dip, x.profit],
    y = 0;
  return chart({
    grid: { left: 6, bottom: 20, right: 10, containLabel: true },
    xAxis: {
      type: "category",
      data: labels,
      axisLabel: { interval: 0, rotate: 15 },
    },
    yAxis: {
      type: "value",
      axisLabel: { formatter: (v) => fmt("profit", v, true) },
    },
    tooltip: {
      trigger: "item",
      formatter: (p) => p.name + " " + fmt("profit", a[p.dataIndex]),
    },
    series: [
      {
        type: "custom",
        data: a.map((v, i) => {
          let prev = i == 4 ? 0 : y;
          y = prev + v;
          return [i, prev, y];
        }),
        encode: { x: 0, y: [1, 2] },
        renderItem: (p, api) => {
          let [x, t] = api.coord([api.value(0), api.value(1)]),
            b = api.coord([api.value(0), api.value(2)])[1],
            w = api.size([1, 0])[0] * 0.55;
          return {
            type: "rect",
            shape: {
              x: x - w / 2,
              y: Math.min(t, b),
              width: w,
              height: Math.abs(t - b),
            },
            style: { fill: t > b ? palette[0] : "#c1111f" },
          };
        },
      },
    ],
  });
}
function region() {
  let a = D.groups.district,
    max = Math.max(...a.map((x) => Math.abs(x.profit)), 1);
  return (
    '<div class="allocationMix">' +
    chart(
      {
        tooltip: {
          trigger: "item",
          formatter: (p) => p.name + " · " + fmt("profit", p.value),
        },
        visualMap: {
          min: -max,
          max,
          show: false,
          inRange: { color: ["#c1111f", "#ebeff7", "#003049"] },
        },
        series: [
          {
            type: "map",
            map: "Bangladesh",
            roam: true,
            top: 6,
            bottom: 4,
            itemStyle: { borderColor: "white" },
            data: a.map((x) => ({ name: x.district, value: x.profit })),
          },
        ],
      },
      "chart",
      (p) => apply("district", [p.name]),
    ) +
    "<small>Loss · red &nbsp; / &nbsp; Profit · navy &nbsp; / &nbsp; Grey · no data<br>BBS & OCHA via geoBoundaries · CC BY 3.0 IGO</small>"
  );
}
function scatter() {
  return chart(
    {
      tooltip: {
        trigger: "item",
        formatter: (p) =>
          p.data[2] +
          " · " +
          fmt("spend", p.data[0]) +
          " / " +
          fmt("roi", p.data[1]),
      },
      grid: { containLabel: true, left: 5, right: 22, top: 15, bottom: 30 },
      xAxis: {
        name: "Investment",
        nameLocation: "middle",
        nameGap: 28,
        axisLabel: { formatter: (v) => fmt("spend", v, true) },
      },
      yAxis: { axisLabel: { formatter: (v) => fmt("roi", v) } },
      series: [
        {
          type: "scatter",
          symbolSize: 10,
          data: D.rows
            .filter((x) => x.roi != null)
            .map((x) => [x.spend, x.roi, x.campaign]),
        },
      ],
    },
    "chart",
    (p) => detail(p.data[2]),
  );
}
const performanceKeys =
  "campaign name method spend revenue profit roi uplift requiredUplift";
function investmentBars(a) {
  const sum = a.reduce((s, x) => s + x.spend, 0);
  return (
    '<div class="mix">' +
    a
      .map((r, i) => {
        const pct = sum ? (100 * r.spend) / sum : 0;
        return `<button onclick="${esc("apply('method',[" + JSON.stringify(r.method) + "])")}" title="Filter to ${esc(r.method)}"><span>${esc(r.method)}</span><strong title="${r.spend}">${fmt("spend", r.spend, true)}</strong><small>${sum ? pct.toFixed(1) + "%" : "—"}</small><i><i style="width:${pct}%;background:${mechanismColor(r.method, i)}"></i></i></button>`;
      })
      .join("") +
    "</div>"
  );
}
function overview() {
  let a = D.groups,
    m = [...a.method].sort((a, b) => b.spend - a.spend),
    rank = [...D.rows].sort((a, b) => b.profit - a.profit);
  return (
    cards(D.total, "profit roi spend revenue", true) +
    grid(
      panel(
        "Sales vs baseline",
        `<div class=sub>By campaign start month</div><div id=trend>${plot(a.month, "month", "actual baseline")}</div>` +
          cards(D.total, "uplift", true),
        7,
        sel(
          "trendType",
          "",
          ["Units", "Revenue"],
          null,
          `$('trend').innerHTML=plot(D.groups.month,'month',this.selectedIndex?'net baseRevenue':'actual baseline');paint()`,
        ),
      ),
      panel(
        "Spend by mechanism",
        "<div class=sub>Share of trade investment</div>" +
          investmentBars(m) +
          cards(D.total, "utilization", true),
        5,
      ),
      panel(
        "Mechanism performance",
        table(a.method, "method spend revenue profit roi", "method"),
        8,
        btn("View campaigns", "go(1)", "arrow-up-right"),
      ),
      panel("Profit by district", region(), 4),
      `<div class=brief><span class=orb></span><div><h2>Commercial insights</h2><p>${esc(D.notes.campaign)} ${esc(D.notes.profit)}</p></div>${btn("Optimize budget", "go(8)", "arrow-up-right", "primary")}</div>`,
      panel("Incremental profit bridge", waterfall(D.total), 6),
      panel("Investment vs ROI", scatter(), 6),
      panel(
        "Top and bottom campaigns",
        table(
          [...new Set([...rank.slice(0, 5), ...rank.slice(-5)])],
          performanceKeys,
          "campaign",
          10,
        ),
      ),
    )
  );
}
function promotionPerformance() {
  let a = [...D.rows].sort((x, y) => x.profit - y.profit);
  const ranking = chart(
    {
      animation: false,
      grid: { left: 2, right: 2, top: 1, bottom: 1 },
      tooltip: {
        trigger: "axis",
        formatter: (items) => {
          const row = a[items[0].dataIndex];
          return row.name + " · " + fmt("profit", row.profit);
        },
      },
      xAxis: {
        type: "category",
        data: a.map((r) => r.campaign),
        axisLabel: { show: false },
        axisLine: { show: true },
        axisTick: { show: false },
      },
      yAxis: { type: "value", show: false },
      series: [
        {
          name: "Incremental profit",
          type: "bar",
          barMaxWidth: 40,
          data: a.map((r) => ({
            value: r.profit,
            itemStyle: { color: r.profit > 0 ? "#003049" : "#c1111f" },
          })),
        },
      ],
    },
    "strip",
    (p) => detail(a[p.dataIndex].campaign),
  );
  return (
    `<div class=review><div class=lead><small>Profitable campaigns</small><strong>${a.filter((r) => r.profit > 0).length} <em>of ${a.length}</em></strong></div>${ranking}<div class=ends><span>Lowest profit · ${fmt("profit", a[0].profit, true)}</span><span>Highest · ${fmt("profit", a.at(-1).profit, true)}</span></div></div>` +
    grid(
      panel(
        "Campaign performance",
        table(a, performanceKeys + " state brand channel", "campaign"),
        12,
        btn("Status", 'pick("state")', "filter"),
      ),
      panel("Spend vs ROI", scatter(), 6),
      panel(
        "Revenue and profitability",
        matrix(
          a.map((x) => ({
            ...x,
            growth: x.revenue > 0 ? "Revenue up" : "Revenue flat or down",
            result: x.profit > 0 ? "Profit up" : "Profit flat or down",
          })),
          "growth",
          "result",
          "count",
        ),
        6,
      ),
      panel(
        "Incremental revenue by mechanism",
        plot(D.groups.method, "method", "revenue", "bar"),
      ),
    )
  );
}
function detail(id) {
  focusId = id;
  let r = D.rows.find((x) => x.campaign == id),
    curve = Array.from({ length: 31 }, (_, i) => {
      let actual = (Math.max(r.actual, r.required || 0, 1) * i) / 20;
      return {
        actual,
        profit:
          actual * (r.realized - r.unitCost - r.variable) -
          r.fixed -
          r.baseContribution -
          r.dip -
          r.cannibalisation,
      };
    });
  show(
    id + " · " + r.name,
    `<p>${esc([r.start, r.end, r.channel, r.product, r.pack, r.method].join(" · "))}</p><div class="actions flex">${btn("Focus campaign", `apply('campaign',[${JSON.stringify(id)}]);go(2)`, "scan-search")}${btn("Ask Analyst", "analyst()", "sparkles")}</div>${cards(r, "revenue profit roi uplift")}${grid(
      panel(
        "Contribution bridge",
        waterfall(r) +
          table(
            [
              "gross",
              "concession",
              "net",
              "cogs",
              "actualContribution",
              "baseContribution",
              "contribution",
              "expenses",
              "cannibalisation",
              "dip",
              "profit",
              "spend",
            ].map((k) => ({ metric: metric(k), amount: r[k] })),
            "metric amount",
            "",
            14,
          ),
      ),
      panel(
        "Break-even analysis",
        (r.required == null
          ? note("No finite break-even at this unit margin.")
          : "") +
          cards(r, "actual required gap requiredUplift breakRevenue safety") +
          plot(curve, "actual", "profit"),
      ),
      panel(
        "Demand and portfolio losses",
        cards(
          r,
          "pre baseline actual post expectedPost gain displaced forward sustained",
        ) +
          note(
            "Periods differ in length. Matched controls cannot rule out unrelated changes. Loss attribution " +
              F.weight * 100 +
              "%.",
          ),
      ),
      panel(
        "Ledger",
        table(
          D.ledger.filter((x) => x.campaign == id),
          "entry kind date amount",
        ),
      ),
    )}`,
  );
}
function matrix(a, x, y, k = "profit") {
  let xx = [...new Set(a.map((r) => r[x]))],
    yy = [...new Set(a.map((r) => r[y]))],
    vals = yy.map((b) =>
      xx.map((c) => {
        let g = a.filter((r) => r[x] == c && r[y] == b);
        return g.length
          ? k == "count"
            ? g.length
            : g.reduce((s, r) => s + r[k], 0)
          : null;
      }),
    ),
    max = Math.max(1, ...vals.flat().map(Math.abs));
  return `<div class=scroll><table><thead><tr><th>${metric(y)}</th>${xx.map((t) => "<th>" + esc(t) + "</th>").join("")}</tr></thead><tbody>${yy.map((b, i) => `<tr><td>${esc(b)}</td>${vals[i].map((v) => `<td title="${v}" style="background:rgba(${v < 0 ? "193,17,31" : "0,48,73"},${v == null ? 0 : 0.05 + (0.28 * Math.abs(v)) / max})">${fmt(k, v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}
async function timeline() {
  let el = $("timeline");
  if (!el) return;
  let x = D.rows[$("event").selectedIndex],
    a = await api("timeline", { filters: { ...F, campaign: [x.campaign] } });
  if (!el.isConnected) return;
  let html = plot(a, "day", "actual baseline");
  let ch = charts["c" + (idx - 1)][0];
  ch.series[0].markArea = {
    silent: true,
    itemStyle: { color: "#00304911" },
    data: [[{ xAxis: "0" }, { xAxis: String(x.duration - 1) }]],
  };
  el.innerHTML = html;
  paint();
}
function forecastBand(a) {
  let html = plot(a, "month", "actual low high baseline"),
    op = charts["c" + (idx - 1)][0];
  op.series.push(
    {
      type: "line",
      showSymbol: false,
      stack: "uncertainty",
      lineStyle: { opacity: 0 },
      data: a.map((x) => x.low),
      tooltip: { show: false },
    },
    {
      type: "line",
      showSymbol: false,
      stack: "uncertainty",
      lineStyle: { opacity: 0 },
      areaStyle: { color: "#0030491a" },
      data: a.map((x) => x.high - x.low),
      tooltip: { show: false },
    },
  );
  return html;
}
function demand() {
  setTimeout(runForecast, 0);
  setTimeout(timeline, 0);
  return grid(
    panel(
      "Promotional demand",
      "<div class=demand>" +
        plot(D.groups.month, "month", "actual baseline units") +
        cards(D.total, "pre actual expectedPost post forward gain") +
        "</div>" +
        `<p>Summed units across different period lengths. Losses use up to ${F.window} observed days after each offer. Positive differences are shown separately.</p>`,
      12,
      btn("Baseline & window", "filters()", "settings-2"),
    ),
    panel(
      "Daily demand around the offer",
      "<div id=timeline></div><small>Day 0 marks launch. Shading covers the offer. Observations end at the last recorded date.</small>",
      12,
      sel(
        "event",
        "Campaign",
        D.rows.map((x) => x.campaign + " · " + x.name),
        null,
        "timeline()",
      ),
    ),
    panel(
      "Forecast a repeat campaign",
      fields(
        input("depth", "Discount (%)", 8, 0, 60),
        input("days", "Duration (days)", 10, 1, 90, 1),
        input("horizon", "Horizon (months)", 6, 1, 24, 1),
      ) +
        btn("Forecast", "runForecast()", "chart-line", "primary") +
        "<div id=prediction>Fitting chronological models…</div>",
    ),
    panel(
      "Campaign counterfactuals",
      table(
        D.rows,
        "campaign product benchmarkUnits baseline uncertainty actual units uplift observedDays post expectedPost dip profit",
        "campaign",
      ) +
        "<small>Uncertainty is the approximate 95% Poisson half-width for matched demand.</small>",
    ),
  );
}
async function runForecast() {
  let el = $("prediction");
  if (!el) return;
  let r = await api("forecast", {
    config: { depth: num("depth"), days: num("days"), horizon: num("horizon") },
  });
  if (!el.isConnected) return;
  analysis.forecast = r;
  el.innerHTML = r.warning
    ? note(r.warning)
    : note(
        esc(r.model) +
          " · Training " +
          r.training +
          " · Test " +
          r.test +
          ". All dataset campaigns train the model. Selected campaigns define the repeat mix. Bounds use the 90th percentile of absolute rolling errors. These are indicative ranges, not causal estimates.",
      ) +
      forecastBand(r.projection) +
      table(r.projection, "month uplift actual low high net profit") +
      "<h3>Test error · uplift fractions</h3>" +
      table(r.metrics, "model validation mae rmse wape bias") +
      "<p>Largest permutation effects · " +
      esc(r.drivers.join(", ")) +
      "</p>";
  paint();
}
function pricing() {
  let actions = `<div class="flex tabs">${btn("Price elasticity", "viewTab=0;render()", "", !viewTab ? "active" : "")}${btn("Cannibalisation", "viewTab=1;render()", "", viewTab ? "active" : "")}</div>`;
  if (viewTab)
    return (
      actions +
      grid(
        panel(
          "Product substitution",
          table(
            D.rows,
            "campaign sku related relatedBase relatedActual displaced displacementRate cannibalisation uplift sustained profit",
            "campaign",
          ) +
            note(
              "Control-adjusted declines are capped at positive incremental units. Attribution is uncertain. Net uplift includes estimated forward buying.",
            ),
        ),
        panel(
          "Displaced units · promoted SKU across columns",
          matrix(D.rows, "sku", "related", "displaced"),
        ),
      )
    );
  setTimeout(async () => {
    let el = $("elastic");
    if (!el) return;
    let r = await api("elasticity");
    if (!el.isConnected) return;
    analysis.elasticity = r;
    el.innerHTML = !r.curve
      ? note(r.warning || "Unstable regression. Broaden the selection.")
      : grid(
          panel(
            "Log-log price response",
            `<div class=hero>${fmt("beta", r.beta)} · ${r.beta >= 0 ? "Unexpected positive relationship" : Math.abs(1 + r.beta) < 0.1 ? "Near unit elastic" : r.beta < -1 ? "Elastic" : "Inelastic"}</div><p>95% robust interval ${r.interval.map((x) => x.toFixed(2)).join(" to ")} · ${r.n} campaigns. Relative prices and demand, adjusted for month, channel, mechanism and incentives. Observational estimate.</p><label>Price adjustment <output id=priceLabel>0%</output><input type=range min=-25 max=25 value=0 oninput="simulate(+value)"></label><div id=simulation></div>`,
          ),
          ...["actual", "net", "profit"].map((k) =>
            panel(metric(k) + " vs price (%)", plot(r.curve, "change", k), 4),
          ),
        );
    if (r.curve) simulate(0);
    paint();
  }, 0);
  return actions + "<div id=elastic>Estimating price response…</div>";
}
function simulate(n) {
  $("priceLabel")
    .parentNode.querySelector("input")
    .style.setProperty("--fill", (n + 25) * 2 + "%");
  $("priceLabel").value = n + "%";
  let a = analysis.elasticity.curve;
  $("simulation").innerHTML = table(
    [a[25], a[n + 25]],
    "change actual net contribution profit arc",
  );
}
function spending() {
  return (
    `<div class=budgetLine><div class=bar><div class=lead><small>Investment used</small><strong>${fmt("utilization", D.total.utilization)}</strong></div>${cards(D.total, "planned spend remaining variance")}</div><div class=track><i style="width:${Math.min(Math.max(D.total.utilization || 0, 0) * 100, 100)}%"></i></div></div>` +
    grid(
      panel(
        "Monthly expenditure",
        plot(D.groups.month, "month", "planned spend", "bar") +
          "<small>Positive variance indicates overspend. Select a group below to filter the ledger.</small>",
      ),
      ...["brand", "method", "channel", "district"].map((k) =>
        panel(
          metric(k) + " spend",
          table(D.groups[k], k + " planned spend variance", k),
          6,
        ),
      ),
      panel(
        "Campaign budgets",
        table(
          D.rows,
          "campaign name planned spend remaining variance utilization",
          "campaign",
        ),
      ),
      panel(
        "Trade spend ledger",
        table(D.ledger, "entry campaign date kind amount", "campaign"),
      ),
    )
  );
}
function channelRanks() {
  const list = [...D.groups.channel].sort((a, b) => b.profit - a.profit);
  return list
    .map(
      (c, i) =>
        `<button class="rank" onclick="apply('channel',[D.groups.channel[${D.groups.channel.indexOf(c)}].channel])"><small>${String(i + 1).padStart(2, "0")}</small>${esc(c.channel)}<strong class="${c.profit < 0 ? "neg" : "pos"}">${fmt("profit", c.profit)}</strong>${icon("arrow-up-right")}</button>`,
    )
    .join("");
}
function channelsPage() {
  return grid(
    panel(
      "Channel returns",
      `<div id=channelChart>${plot(D.groups.channel, "channel", "roi", "bar")}</div>`,
      7,
      sel(
        "channelMetric",
        "",
        ["Promotion ROI", "Incremental profit"],
        null,
        `$('channelChart').innerHTML=plot(D.groups.channel,'channel',this.selectedIndex?'profit':'roi','bar');paint()`,
      ),
    ),
    panel("Profit by channel", channelRanks(), 5),
    panel(
      "Channel scorecard",
      table(
        D.groups.channel,
        "channel spend units revenue profit roi uplift cannibalisation dip winRate perCampaign",
        "channel",
      ) +
        note(
          "Compare profit per campaign and weighted uplift alongside total returns. Channel mix can differ by brand and offer.",
        ),
      12,
      btn("Compare channels", 'pick("channel")', "filter"),
    ),
    panel(
      "Incremental profit by mechanism",
      matrix(D.rows, "channel", "method") +
        note(
          D.groups.channel
            .map((c) => {
              let a = D.rows.filter((x) => x.channel == c.channel),
                b = methods
                  .map((m) => [m, a.filter((x) => x.method == m)])
                  .filter((x) => x[1].length)
                  .map(([m, g]) => [m, g.reduce((s, x) => s + x.profit, 0)])
                  .sort((a, b) => b[1] - a[1])[0];
              return (
                esc(c.channel) + " · " + b[0] + " led at " + fmt("profit", b[1])
              );
            })
            .join("<br>"),
        ),
    ),
    panel(
      "Brand contribution to incremental profit",
      matrix(D.rows, "channel", "brand"),
    ),
  );
}
