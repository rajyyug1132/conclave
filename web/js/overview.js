// First page: version 2 on the new stocks.
import { byId, capital, choice, COLORS, mark, percent, signed } from "./format.js";
import { barChart, lineChart } from "./charts.js";
import { START } from "./decisions.js";
import { ranking, tileStyle } from "./votes.js";

const NAMES = { v2: "Version 2", v1: "Version 1", hold: "Buy and hold" };

function figures(result) {
  const { v2, hold } = result;
  const rows = [
    ["Profit per year", percent(v2.yearly), `Buy and hold ${percent(hold.yearly)}`],
    ["Worst drop", percent(-v2.drawdown), `Buy and hold ${percent(-hold.drawdown)}`],
    ["Sharpe", v2.sharpe.toFixed(2), `Buy and hold ${hold.sharpe.toFixed(2)}`],
    ["Trades won", percent(v2.win_rate, 0), `${v2.trades} trades`],
  ];
  byId("figures").innerHTML = rows
    .map(([name, value, note]) => `<div><dt>${name}</dt><dd>${value}<small>${note}</small></dd></div>`)
    .join("");
}

function checks(results) {
  const count = (test) => results.filter(test).length;
  const luck = results.map((r) => r.beats_random * 100);
  const rows = [
    [count((r) => r.v2.yearly > r.v1.yearly), "More profit than version 1"],
    [count((r) => r.v2.drawdown > r.hold.drawdown), "Smaller worst drop than buy and hold"],
    [count((r) => r.v2.yearly > r.hold.yearly), "More profit than buy and hold"],
    [
      count((r) => r.beats_random >= 0.95),
      "Better than votes on random dates",
      `It beats ${Math.min(...luck).toFixed(0)}% to ${Math.max(...luck).toFixed(0)}% of 500 random runs. Proof needs 95%.`,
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

// Each rule, its limit, and the worst result in this group.
function riskLimits(limits, result, reached) {
  const whole = (value) => percent(value, 0);
  const times = (n) => (n === 1 ? "1 time" : `${n} times`);
  const rows = [
    [
      "Loss on one trade",
      whole(limits.risk_per_trade),
      percent(-result.worst_trade, 2),
      "Position size and stop",
    ],
    [
      "Loss in one month",
      whole(limits.month_loss_limit),
      percent(-result.worst_month),
      `No new buys: ${times(reached.month)}`,
    ],
    [
      "Total drop",
      whole(limits.total_loss_limit),
      percent(-result.drawdown),
      `Sell all: ${times(reached.total)}`,
    ],
    [
      "Stocks at one time",
      `${limits.max_positions}`,
      `${reached.stocks}`,
      `At most ${whole(limits.max_position)} in each`,
    ],
  ];
  const head = "<tr><th>Rule</th><th>Limit</th><th>Worst in test</th><th>Action</th></tr>";
  byId("limits").innerHTML =
    head + rows.map((row) => `<tr>${row.map((cell) => `<td>${cell}</td>`).join("")}</tr>`).join("");
  byId("limitsNote").textContent =
    "Percentages are of the account. The system acts after a limit is reached, so a loss can go past it. We never borrow, and we never sell short.";
}

export function overview(data, version, openDecision) {
  const results = data.v2.new_2023_2026;
  const { groups, days, limits } = data.v2_page;
  checks(results);
  groupTable(results);
  smallBoard(version, openDecision);
  choice(
    byId("group"),
    groups.map((_, i) => capital(`group ${i + 1}`)),
    (i) => {
      figures(results[i]);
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
