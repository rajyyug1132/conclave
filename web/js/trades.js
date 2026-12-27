// The list of trades.
import { byId, choice, percent, pips } from "./format.js";

const ORDER = {
  latest: (a, b) => b.bought.localeCompare(a.bought),
  best: (a, b) => b.result - a.result,
  worst: (a, b) => a.result - b.result,
};
let index, trades, count;

function row(trade) {
  const { stock, result, votes, bought, sold, why } = trade;
  return `<tr>
    <td><button class="link" data-stock="${stock}" data-bought="${bought}" aria-label="Show the votes for ${stock}">${stock}</button></td>
    <td class="${result > 0 ? "gain" : "loss"}">${percent(result)}</td>
    <td>${pips(votes)}</td>
    <td>${bought}</td>
    <td>${sold}</td>
    <td>${why}</td>
  </tr>`;
}

function show() {
  const rows = [...trades].sort(ORDER[byId("tradeSort").value]).slice(0, count);
  byId("tradeCount").textContent = `${rows.length} of ${trades.length} trades`;
  byId("tradeMore").hidden = rows.length === trades.length;
  const head =
    "<tr><th>Stock</th><th>Result</th><th>Votes to buy</th><th>Bought</th><th>Sold</th><th>Sold because</th></tr>";
  byId("tradeTable").innerHTML = head + rows.map(row).join("");
}

function summary() {
  const share = (test) => percent(trades.filter(test).length / trades.length, 0);
  byId("tradeSummary").textContent =
    `${share((t) => t.result > 0)} of these trades made a profit. The votes decided ${share((t) => t.why === "sell vote")} of the sales.`;
}

export function tradeList(all, openDecision) {
  byId("tradeTable").addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    const { stock, bought } = button.dataset;
    openDecision(index, stock, all[index].days.indexOf(bought) - 1); // the votes of the day before
  });
  byId("tradeSort").addEventListener("change", () => {
    count = 25;
    show();
  });
  byId("tradeMore").addEventListener("click", () => {
    count += 25;
    show();
  });
  choice(
    byId("tradeVersion"),
    all.map((v) => v.name),
    (i) => {
      index = i;
      trades = all[i].trades;
      count = 25;
      summary();
      show();
    },
  );
}
