// Version 1: factor switches, luck test and all versions that we tried.
import { byId, capital, COLORS, percent } from "./format.js";
import { lineChart } from "./charts.js";
import { parts, ruler } from "./rulers.js";

const label = (name) => (name === "heartbeat" ? "Filing heartbeat" : capital(name));

function switches(data) {
  const { open_page: page, open } = data;
  const on = data.names.map(() => true);
  const buttons = byId("switches");
  buttons.innerHTML = data.names
    .map(
      (name, i) => `<button class="switch" role="switch" data-factor="${i}">${label(name)}<i></i></button>`,
    )
    .join("");

  const show = () => {
    [...buttons.children].forEach((b, i) => b.setAttribute("aria-checked", on[i]));
    const run = page.switches[on.map(Number).join("")]; // report.py ran the backtest for each combination
    lineChart(byId("switchChart"), page.days, [
      { name: "Buy and hold", color: COLORS.hold, values: page.hold },
      { name: "Version 1", color: COLORS.v1, values: run.curve, width: 3, fill: true },
    ]);
    const rows = [
      ["Profit per year", percent(run.yearly), percent(open.hold.yearly)],
      ["Worst drop", percent(-run.drawdown), percent(-open.hold.drawdown)],
      ["Sharpe", run.sharpe.toFixed(2), open.hold.sharpe.toFixed(2)],
    ];
    byId("switchFigures").innerHTML = rows
      .map(
        ([name, value, hold]) => `<div><dt>${name}</dt><dd>${value} <small>hold ${hold}</small></dd></div>`,
      )
      .join("");
  };

  buttons.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    const i = Number(button.dataset.factor);
    if (on[i] && on.filter(Boolean).length === 1) return; // one factor must stay on
    on[i] = !on[i];
    show();
  });
  show();
}

function luck(data) {
  const { shuffle } = data.open;
  byId("luck").innerHTML = data.names
    .map(
      (name) =>
        `<div class="row"><span>${label(name)}</span><b>${percent(shuffle[name], 0)}</b>${ruler(parts(51, [shuffle[name], "var(--violet)"]), 0.95)}</div>`,
    )
    .join("");
  byId("luckNote").textContent =
    "Share of 500 runs with random dates that the real system beats. The white line is 95%. No factor reaches it.";
}

function tables(data) {
  const { versions, designs } = data.open;
  const cell = (b, s) =>
    `<td class="${b === "+3" && s === "-1" ? "strong" : ""}">${percent(versions[`${b}/${s}`].yearly)}</td>`;
  byId("cutoffs").innerHTML =
    "<tr><th>Buy at</th><th>Sell at 0</th><th>Sell at -1</th><th>Sell at -2</th></tr>" +
    ["+2", "+3", "+4"]
      .map((b) => `<tr><td>${b}</td>${["+0", "-1", "-2"].map((s) => cell(b, s)).join("")}</tr>`)
      .join("");
  byId("designs").innerHTML =
    "<tr><th>Design</th><th>Per year</th><th>Sharpe</th></tr>" +
    Object.entries(designs)
      .map(
        ([name, d], i) =>
          `<tr><td>${capital(name.slice(2))}</td><td class="${i ? "" : "strong"}">${percent(d.yearly)}</td><td>${d.sharpe.toFixed(2)}</td></tr>`,
      )
      .join("");
}

export function version1(data) {
  switches(data);
  luck(data);
  tables(data);
}
