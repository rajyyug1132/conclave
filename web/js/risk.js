// Risk on the first page: the limits, and the price of lower risk.
import { byId, capital, percent } from "./format.js";

const whole = (value) => percent(value, 0);

// Each rule, its limit, and the worst result in this group.
export function riskLimits(limits, result, reached) {
  const times = (n) => (n === 1 ? "1 time" : `${n} times`);
  const rows = [
    [
      "Loss on one trade",
      whole(limits.risk_per_trade),
      percent(-result.worst_trade, 2),
      `Stop acted: ${times(reached.stops)}`,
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
      `At most ${whole(limits.max_position)} in each at the buy`,
    ],
  ];
  const head = "<tr><th>Rule</th><th>Limit</th><th>Worst in test</th><th>Action</th></tr>";
  byId("limits").innerHTML =
    head + rows.map((row) => `<tr>${row.map((cell) => `<td>${cell}</td>`).join("")}</tr>`).join("");
  const events = reached.events.map(([day, text]) => `<li><span>${day}</span>${capital(text)}</li>`);
  byId("events").innerHTML = events.join("") || "<li>No monthly or total limit acted in this group.</li>";
  byId("limitsNote").textContent =
    "Percentages are of the account. The system acts after a limit is reached, so a loss can go past it. The month limit does not sell. After a sale of all stocks, the total limit starts again from the new value. We never borrow, and we never sell short.";
}

// Version 2 against buy and hold, and against buy and hold with the same share of the money in stocks.
export function priceOfRisk(result, { reached, volatility, winners }) {
  const { v2, hold, hold_same_share: same } = result;
  const invested = whole(v2.invested);
  const rows = [
    ["Money in stocks", () => invested],
    ["Profit per year", (r) => percent(r.yearly)],
    ["Volatility", (r, key) => percent(volatility[key])],
    ["Worst drop", (r) => percent(-r.drawdown)],
    ["Worst month", (r) => percent(-r.worst_month)],
    ["Sharpe", (r) => r.sharpe.toFixed(2)],
    ["Winners", (r, key) => whole(winners[key])],
  ];
  const cells = (name, write) => {
    const full = name === "Money in stocks" ? "100%" : write(hold, "hold");
    return `<tr><td>${name}</td><td class="strong">${write(v2, "v2")}</td><td>${full}</td><td>${write(same, "same")}</td></tr>`;
  };
  byId("price").innerHTML =
    "<tr><th></th><th>Version 2</th><th>Buy and hold</th><th>Same money</th></tr>" +
    rows.map(([name, write]) => cells(name, write)).join("");
  byId("priceNote").textContent =
    `One trade can lose about 1% of the account, so a position is small: ${percent(reached.average_size)} on average. ` +
    `${whole(1 - v2.invested)} of the money stayed in cash. It missed the strong market, and it also missed the falls. ` +
    "The Sharpe is lower, so this is less risk and not a better deal. " +
    "Winners: the trades with a profit, or for buy and hold, the stocks that rose.";
}
