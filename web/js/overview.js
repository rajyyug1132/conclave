// First page: version 2 on the new stocks.
import { byId, capital, choice, COLORS, mark, percent, signed } from "./format.js";
import { barChart, lineChart } from "./charts.js";
import { START } from "./decisions.js";
import { priceOfRisk, riskLimits } from "./risk.js";
import { ranking, tileStyle } from "./votes.js";

const NAMES = { v2: "Version 2", v1: "Version 1", hold: "Buy and hold" };

function figures(result) {
  const { v2, hold } = result;
  const rows = [
    ["Profit per year", percent(v2.yearly), `Buy and hold ${percent(hold.yearly)}`],
    ["Worst drop", percent(-v2.drawdown), `Buy and hold ${percent(-hold.drawdown)}`],
    ["Worst month", percent(-v2.worst_month), `Buy and hold ${percent(-hold.worst_month)}`],
    ["Sharpe", v2.sharpe.toFixed(2), `Buy and hold ${hold.sharpe.toFixed(2)}`],
  ];
  byId("figures").innerHTML = rows
    .map(([name, value, note]) => `<div><dt>${name}</dt><dd>${value}<small>${note}</small></dd></div>`)
    .join("");
}

function checks(results) {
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
  byId("checks").innerHTML = rows
    .map(
      ([n, text, note]) =>
        `<li>${mark(n === 3 ? 1 : -1)}<span>${text}<small>${note || `${n} of 3 groups`}</small></span></li>`,
    )
    .join("");
}

function groupTable(results) {
  const keys = { v2: "Version 2", v1: "Version 1", hold: "Buy and hold", hold_same_share: "Same money" };
  const head = `<tr><th>Group</th>${Object.values(keys)
    .map((name) => `<th>${name}</th>`)
    .join("")}</tr>`;
  byId("groups").innerHTML =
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

// The five factors, and what gives a vote for or against.
function factorTable(version, reasons) {
  const rows = version.factors.map(
    (name) => `<tr><td>${capital(name)}</td><td>${reasons[name][1]}</td><td>${reasons[name][-1]}</td></tr>`,
  );
  byId("factors").innerHTML = "<tr><th>Factor</th><th>+1 if</th><th>-1 if</th></tr>" + rows.join("");
  byId("factorsNote").textContent =
    `All other cases are 0. Add the five votes. At ${signed(version.buy)} or more, buy at the next open. ` +
    `At ${signed(version.sell)} or less, sell. Each vote has the same weight.`;
}

function smallBoard(version, openDecision) {
  const day = version.days.indexOf(START.date);
  byId("smallBoardTitle").textContent = `Votes on ${START.date}`;
  byId("smallBoard").innerHTML = ranking(version, day)
    .map(
      ({ name, total }) =>
        `<button data-stock="${name}" aria-label="${name}, ${signed(total)} votes" style="${tileStyle(total)}">${name}</button>`,
    )
    .join("");
  byId("smallBoard").addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (button) openDecision(0, button.dataset.stock, day);
  });
}

export function overview(data, version, openDecision) {
  const results = data.v2.new_2023_2026;
  const { groups, days, limits, together } = data.v2_page;
  checks(results);
  byId("together").textContent =
    `All groups together: ${percent(together.v2.yearly)} per year against ${percent(together.hold.yearly)}.`;
  groupTable(results);
  factorTable(version, data.reasons);
  smallBoard(version, openDecision);
  choice(
    byId("group"),
    groups.map((_, i) => capital(`group ${i + 1}`)),
    (i) => {
      figures(results[i]);
      priceOfRisk(results[i], groups[i]);
      riskLimits(limits, results[i].v2, groups[i].reached);
      lineChart(
        byId("growth"),
        days,
        ["hold", "v1", "v2"].map((k) => ({
          name: NAMES[k],
          color: COLORS[k],
          values: groups[i][k],
          width: k === "v2" ? 3 : 2,
          fill: k === "v2",
        })),
      );
      const years = Object.keys(groups[i].years.v2);
      barChart(
        byId("years"),
        years,
        ["v2", "hold"].map((k) => ({
          name: NAMES[k],
          color: COLORS[k],
          values: years.map((y) => groups[i].years[k][y]),
        })),
        (v) => percent(v, 0),
      );
    },
  );
}
