// The vote board, and the five votes of one stock on one day.
import { byId, capital, choice, mark, percent, pips, signed, sum } from "./format.js";
import { voteChart } from "./charts.js";
import { decide, isBright, ranking, tileStyle, unpack } from "./votes.js";

const LABELS = { heartbeat: "Filing heartbeat" };
export const START = { stock: "COF", date: "2026-12-11" };
let version, reasons, day, stock, selectVersion;

function tile({ name, votes, total, trade }) {
  const label = `${name}, ${signed(total)} votes${trade ? ", in a portfolio" : ""}`;
  return `<button class="tile ${trade ? "held" : ""}" data-stock="${name}" aria-label="${label}"
    aria-pressed="${name === stock}" style="${tileStyle(total)}">${name}<b>${signed(total)}</b>${pips(votes, isBright(total))}</button>`;
}

function ballot(name, vote) {
  return `<li>${mark(vote)}
    <span>${LABELS[name] || capital(name)}<small>${capital(reasons[name][vote])}</small></span>
    <b>${signed(vote)}</b></li>`;
}

function board() {
  const rows = ranking(version, day);
  byId("boardTitle").textContent =
    `${rows.filter((r) => r.action === "buy").length} of ${rows.length} stocks have a buy vote`;
  byId("board").innerHTML = rows.map(tile).join("");
}

function detail() {
  const { votes, total, trade, action } = decide(version, stock, day);
  byId("stock").value = stock;
  byId("verdict").textContent = `${signed(total)} votes: ${action}`;
  const rule = `Buy at ${signed(version.buy)} or more, sell at ${signed(version.sell)} or less.`;
  byId("verdictNote").textContent = trade
    ? `${rule} It held this stock from ${trade.bought} to ${trade.sold}, with a result of ${percent(trade.result)}.`
    : `${rule} It did not hold this stock on this day.`;
  byId("ballots").innerHTML = version.factors.map((name, k) => ballot(name, votes[k])).join("");
  const first = Math.max(0, day - 59);
  const totals = Array.from({ length: day - first + 1 }, (_, i) =>
    sum(unpack(version.votes[stock], first + i)),
  );
  voteChart(byId("history"), totals, version.buy, (t) =>
    t > 0 ? "var(--mint)" : t < 0 ? "var(--coral)" : "var(--soft)",
  );
}

function show() {
  byId("day").value = version.days[day];
  byId("dayBack").disabled = day === 0;
  byId("dayNext").disabled = day === version.days.length - 1;
  board();
  detail();
}

function goTo(date) {
  const next = version.days.findIndex((d) => d > date); // a weekend or holiday shows the trading day before it
  day = next === -1 ? version.days.length - 1 : Math.max(0, next - 1);
  show();
}

// On a small screen, the reasons are below the board.
function scrollToReasons() {
  if (matchMedia("(max-width: 1180px)").matches) byId("detail").scrollIntoView();
}

// Open one stock on one day from another page.
export function openDecision(index, name, chosenDay) {
  selectVersion(index);
  stock = name;
  day = chosenDay;
  show();
  addEventListener("hashchange", scrollToReasons, { once: true });
  location.hash = "decisions";
}

export function decisions(data, all) {
  reasons = data.reasons;
  byId("day").addEventListener("change", (e) => e.target.value && goTo(e.target.value));
  byId("dayBack").addEventListener("click", () => {
    day -= 1;
    show();
  });
  byId("dayNext").addEventListener("click", () => {
    day += 1;
    show();
  });
  byId("stock").addEventListener("change", (e) => {
    stock = e.target.value;
    show();
  });
  byId("board").addEventListener("click", (e) => {
    const chosen = e.target.closest("button");
    if (!chosen) return;
    stock = chosen.dataset.stock;
    show();
    scrollToReasons();
  });
  selectVersion = choice(
    byId("decisionVersion"),
    all.map((v) => v.name),
    (i) => {
      version = all[i];
      byId("stock").innerHTML = Object.keys(version.votes)
        .sort()
        .map((name) => `<option>${name}</option>`)
        .join("");
      byId("day").min = version.days[0];
      byId("day").max = version.days.at(-1);
      stock = i === 0 ? START.stock : "BA";
      goTo(i === 0 ? START.date : "2020-02-28");
    },
  );
}
