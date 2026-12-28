// The vote board, and the five votes of one stock on one day.
import { byId, capital, choice, mark, percent, pips, signed, sum } from "./format.js";
import { voteChart } from "./charts.js";
import { ruler } from "./rulers.js";
import { loadValues, valueOf } from "./values.js";
import { decide, isBright, ranking, tileStyle, unpack } from "./votes.js";

const LABELS = { heartbeat: "Filing heartbeat" };
let version, reasons, day, stock, selectVersion;

function tile({ name, votes, total, trade }) {
  const label = `${name}, ${signed(total)} votes${trade ? ", in a portfolio" : ""}`;
  return `<button class="tile ${trade ? "held" : ""}" data-stock="${name}" aria-label="${label}"
    aria-pressed="${name === stock}" style="${tileStyle(total)}">${name}<b>${signed(total)}</b>${pips(votes, isBright(total))}</button>`;
}

// The scale of one factor: red ticks give -1, green ticks give +1, and the white line is the value.
function scale({ number, ruler: [left, against, good, right] }) {
  const place = (value) => Math.min(1, Math.max(0, (value - left) / (right - left)));
  const colors = Array.from({ length: 41 }, (_, i) => {
    const at = i / 40;
    return at >= place(good) ? "var(--lime)" : at <= place(against) ? "var(--coral)" : null;
  });
  return ruler(colors, number === null ? null : place(number), 0);
}

// One vote, its reason, and the measured value with the levels that give +1 and -1.
function ballot(name, vote, measured) {
  const value = measured
    ? `<small class="value"><strong>${measured.value}</strong> ${measured.label}</small>${scale(measured)}
       <small class="ends"><span>-1: ${measured.minus}</span><span>+1: ${measured.plus}</span></small>`
    : "";
  return `<li>${mark(vote)}
    <span>${LABELS[name] || capital(name)}<small>${capital(reasons[name][vote])}</small></span>
    <b>${signed(vote)}</b>${value && `<div>${value}</div>`}</li>`;
}

async function ballots(votes) {
  const [shown, name, date] = [version, stock, day];
  const write = (file) =>
    (byId("ballots").innerHTML = shown.factors
      .map((factor, k) => ballot(factor, votes[k], file && valueOf(file, name, factor, k, date)))
      .join(""));
  write(null);
  const file = await loadValues(shown.number).catch(() => null);
  // The user can select another stock while the file loads.
  if (file && shown === version && name === stock && date === day) write(file);
}

// What the system did after this decision.
function result(action, trade) {
  if (trade) {
    return `It held this stock from ${trade.bought} to ${trade.sold}, with a result of ${percent(trade.result)}.`;
  }
  const date = version.days[day];
  const next = version.trades.find((t) => t.stock === stock && t.bought === version.days[day + 1]);
  if (action !== "buy") return "It did not hold this stock on this day.";
  if (next) return `It bought at the next open, on ${next.bought}. The result was ${percent(next.result)}.`;
  const reason = version.noBuy(stock, day);
  return reason
    ? `It did not buy. ${reason}`
    : `It did not buy after ${date}: no free place, or a loss limit.`;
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
  byId("detail").dataset.action = action;
  byId("verdict").textContent = `${signed(total)} votes: ${action}`;
  const rule = `Buy at ${signed(version.buy)} or more, sell at ${signed(version.sell)} or less.`;
  byId("verdictNote").innerHTML = `${rule} ${result(action, trade)}`.replace(
    /\d{4}-\d\d-\d\d/g,
    "<time>$&</time>", // a date stays on one line
  );
  ballots(votes);
  const first = Math.max(0, day - 59);
  const totals = Array.from({ length: day - first + 1 }, (_, i) =>
    sum(unpack(version.votes[stock], first + i)),
  );
  voteChart(byId("history"), totals, version.buy, (t) =>
    t > 0 ? "var(--lime)" : t < 0 ? "var(--coral)" : "var(--soft)",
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
      stock = version.start.stock;
      goTo(version.start.date);
    },
  );
}
