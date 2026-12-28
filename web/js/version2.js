// Version 2 on the new stocks of 2023 to 2026.
import { byId, choice, percent } from "./format.js";
import { checks, figures, growthChart, yearChart } from "./panels.js";
import { priceOfRisk, riskLimits } from "./risk.js";

function headline(result) {
  const { v2, hold } = result;
  figures("figures2", [
    ["Profit per year", percent(v2.yearly), `Buy and hold ${percent(hold.yearly)}`],
    ["Worst drop", percent(-v2.drawdown), `Buy and hold ${percent(-hold.drawdown)}`],
    ["Worst month", percent(-v2.worst_month), `Buy and hold ${percent(-hold.worst_month)}`],
    ["Sharpe", v2.sharpe.toFixed(2), `Buy and hold ${hold.sharpe.toFixed(2)}`],
  ]);
}

function proof(results) {
  const count = (test) => results.filter(test).length;
  const luck = results.map((r) => r.beats_random * 100);
  const smaller = (r) => r.v2.drawdown > r.hold.drawdown && r.v2.worst_month > r.hold.worst_month;
  const cash = 1 - results.reduce((all, r) => all + r.v2.invested, 0) / results.length;
  const rows = [
    [count((r) => r.v2.yearly > r.v1.yearly), "More profit than version 1"],
    [
      count(smaller),
      "Smaller worst drop and worst month than buy and hold",
      `${count(smaller)} of 3 groups, mainly because about ${percent(cash, 0)} of the money was in cash.`,
    ],
    [count((r) => r.v2.yearly > r.hold.yearly), "More profit than buy and hold"],
    [count((r) => r.v2.sharpe > r.hold.sharpe), "Better Sharpe (profit for the risk) than buy and hold"],
    [
      count((r) => r.beats_random >= 0.95),
      "Better than votes on random dates",
      `It beats ${Math.min(...luck).toFixed(0)}% to ${Math.max(...luck).toFixed(0)}% of 500 random runs. Below 50%, the typical random run was better. Proof needs 95%.`,
    ],
  ];
  checks(
    "checks2",
    rows.map(([n, text, note]) => [n === 3, text, note || `${n} of 3 groups`]),
  );
}

function groupTable(results) {
  const keys = { v2: "Version 2", v1: "Version 1", hold: "Buy and hold", hold_same_share: "Same money" };
  const head = `<tr><th>Group</th>${Object.values(keys)
    .map((name) => `<th>${name}</th>`)
    .join("")}</tr>`;
  byId("groups2").innerHTML =
    head +
    results
      .map(
        (r, i) =>
          `<tr><td>${i + 1}</td>${Object.keys(keys)
            .map((k) => `<td class="${k === "v2" ? "strong" : ""}">${percent(r[k].yearly)}</td>`)
            .join("")}</tr>`,
      )
      .join("");
}

export function version2(data) {
  const results = data.v2.new_2023_2026;
  const { groups, days, limits, together } = data.v2_page;
  proof(results);
  byId("together2").textContent =
    `All groups together: ${percent(together.v2.yearly)} per year against ${percent(together.hold.yearly)}.`;
  groupTable(results);
  choice(
    byId("group2"),
    groups.map((_, i) => `Group ${i + 1}`),
    (i) => {
      headline(results[i]);
      priceOfRisk(results[i], groups[i]);
      riskLimits(limits, results[i].v2, groups[i].reached);
      growthChart("growth2", days, groups[i], { hold: "Buy and hold", v1: "Version 1", v2: "Version 2" });
      yearChart("years2", groups[i].years, { v2: "Version 2", hold: "Buy and hold" });
    },
  );
}
