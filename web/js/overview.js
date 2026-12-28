// First page: version 3 on the new stocks of 2007 to 2013.
import { byId, capital, choice, mark, percent, signed } from "./format.js";
import { checks, figures, growthChart, table, yearChart } from "./panels.js";
import { dots } from "./dots.js";
import { gauge, parts, ruler } from "./rulers.js";
import { ranking, tileStyle } from "./votes.js";

const label = (name) => (name === "heartbeat" ? "Filing heartbeat" : capital(name));
const LIME = "var(--lime)";
const PEACH = "var(--peach)";
const CORAL = "var(--coral)";
const change = (value) => `${value > 0 ? "+" : ""}${value.toFixed(2)}`;

function headline({ numbers: { v3, hold }, crash }) {
  figures("figures", [
    ["Profit per year", percent(v3.yearly), `Buy and hold ${percent(hold.yearly)}`],
    ["Worst drop", percent(-v3.drawdown), `Buy and hold ${percent(-hold.drawdown)}`],
    ["Fall in the crash", percent(crash.v3), `Buy and hold ${percent(crash.hold)}. Oct 2007 to Mar 2009`],
    ["Sharpe", v3.sharpe.toFixed(2), `Buy and hold ${hold.sharpe.toFixed(2)}`],
  ]);
}

// Edge: one tick is one percent of the random runs.
function edge({ groups, random }) {
  const beaten = random.together.sharpe;
  const good = beaten >= 0.95;
  const runs = random.runs.toLocaleString("en-US");
  byId("edgeTitle").innerHTML = `${mark(good ? 1 : -1)}Edge: ${good ? "passed" : "did not pass"}`;
  gauge(byId("gauge"), {
    value: beaten,
    need: 0.95,
    center: percent(beaten, 0),
    note: `of ${runs} random runs`,
  });
  byId("edgeGroups").innerHTML = groups
    .map((_, i) => {
      const { sharpe } = random.groups[i];
      const scale = ruler(parts(51, [sharpe, LIME], [0.95, CORAL]), 0.95);
      return `<div class="row"><span>Group ${i + 1}</span><b>${percent(sharpe, 0)}</b>${scale}</div>`;
    })
    .join("");
  byId("edgeNote").textContent =
    `Version 3 has a better Sharpe than ${percent(beaten, 0)} of ${runs} runs with the votes moved to other dates. Proof needs 95%, the white line. The red ticks are the missing part.`;
}

// Risk: one tick is one percent of the account.
function risk({ groups }) {
  const safe = groups.filter(({ numbers }) => -numbers.v3.drawdown < 0.2).length;
  byId("riskTitle").innerHTML = `${mark(safe === 3 ? 1 : -1)}Risk: ${safe === 3 ? "passed" : "did not pass"}`;
  byId("riskGroups").innerHTML = groups
    .map(({ numbers: { v3, hold } }, i) => {
      const scale = ruler(parts(71, [-v3.drawdown / 0.7, LIME], [-hold.drawdown / 0.7, PEACH]), 0.2 / 0.7);
      return `<div class="row"><span>Group ${i + 1}</span><b>${percent(-v3.drawdown)} <em>${percent(-hold.drawdown)}</em></b>${scale}</div>`;
    })
    .join("");
  byId("riskNote").textContent =
    `The worst drop from the highest value. The white line is our limit, 20%. Version 3 stayed below it in ${safe} of 3 groups. We set both lines, edge and risk, before the test.`;
}

function proof({ groups }) {
  const count = (test) => groups.filter(({ numbers: n }) => test(n)).length;
  const compare = [
    [(n) => n.v3.yearly > n.hold.yearly, "More profit than buy and hold"],
    [(n) => n.v3.sharpe > n.hold.sharpe, "Better Sharpe (profit for the risk) than buy and hold"],
    [(n) => n.v3.sharpe > n.v2_rules.sharpe, "Better Sharpe than the rules of version 2"],
  ];
  checks(
    "checks",
    compare.map(([test, text]) => [count(test) === 3, text, `${count(test)} of 3 groups`]),
  );
}

// The five factors, and what gives a vote for or against.
function factorTable(version, reasons) {
  table(
    "factors",
    ["Factor", "+1 if", "-1 if"],
    version.factors.map((name) => [label(name), reasons[name][1], reasons[name][-1]]),
  );
  byId("factorsNote").textContent =
    `All other cases are 0. Add the five votes. At ${signed(version.buy)} or more, buy at the next open. ` +
    `At ${signed(version.sell)} or less, sell. Each vote has the same weight.`;
}

function smallBoard(version, openDecision) {
  const { date } = version.start;
  const day = version.days.indexOf(date);
  const rows = ranking(version, day);
  const buys = rows.filter((row) => row.action === "buy").length;
  const held = rows.filter((row) => row.trade).length;
  byId("smallBoardTitle").textContent = `Votes on ${date}, in the crash`;
  byId("smallBoardNote").textContent =
    `${buys === 1 ? "1 stock" : buys ? `${buys} stocks` : "No stock"} had a buy vote on this day, and the three accounts held ${held} stocks in total. ` +
    "Green means more votes for, and red means more votes against. Select a stock to see its reasons.";
  byId("smallBoard").innerHTML = rows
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

// Each limit is at two thirds of its ruler. One tick is 5% of the limit.
function limitRulers({ limits, limits_off: off }, group) {
  byId("limits").innerHTML = limits
    .map(({ rule, groups, used }) => {
      const text = capital(groups[group]);
      const state = text.includes("missed") ? ' class="missed"' : "";
      if (!used) return `<div class="row long"><span>${rule}</span><small>${text}</small></div>`;
      const share = used[group];
      const goal = rule.startsWith("Profit");
      const inside = [Math.min(share, 1) / 1.5, goal ? "var(--violet)" : LIME];
      const scale = ruler(parts(31, inside, [share / 1.5, CORAL]), 1 / 1.5, 5);
      return `<div class="row long"><span>${rule}</span>${scale}<small${state}>${text}</small></div>`;
    })
    .join("");
  table(
    "limitsOff",
    ["Off", "Per year", "Worst drop", "Sharpe"],
    off.map(({ name, groups }) => {
      const { yearly, drawdown, sharpe } = groups[group];
      return [name, percent(yearly), percent(-drawdown), sharpe.toFixed(2)];
    }),
  );
}

function sourceTable(factors) {
  table(
    "sources",
    ["Factor", "What one source found", "Helped"],
    factors.map(({ name, why, found, source, link, helped }) => [
      `${label(name)}<small>${why}</small>`,
      `${found}. <a href="${link}">${source}</a>`,
      helped.map(change).join("<br>"),
    ]),
  );
}

function groupTable({ groups, together }) {
  const names = { v3: "Version 3", v2_rules: "Older rules", hold: "Buy and hold" };
  const row = (name, numbers) => [
    name,
    ...Object.keys(names).map(
      (key) => `${percent(numbers[key].yearly)}<small>${percent(-numbers[key].drawdown)}</small>`,
    ),
  ];
  const rows = groups.map((group, i) => row(i + 1, group.numbers));
  table("groups", ["Group", ...Object.values(names)], [...rows, row("All", together)]);
}

export function overview(data, version, openDecision) {
  const { v3 } = data;
  const { together } = v3;
  byId("together").textContent =
    `All groups together: ${percent(together.v3.yearly)} per year with a worst drop of ${percent(-together.v3.drawdown)}. ` +
    `Buy and hold: ${percent(together.hold.yearly)} with ${percent(-together.hold.drawdown)}.`;
  edge(v3);
  risk(v3);
  proof(v3);
  factorTable(version, data.reasons);
  smallBoard(version, openDecision);
  sourceTable(v3.factors);
  checks(
    "predictions3",
    v3.predictions.map(([text, result, correct]) => [
      correct,
      text,
      `${correct ? "Correct" : "Wrong"}: ${result}`,
    ]),
  );
  groupTable(v3);
  const { stocks, size, invested } = v3.held_2009;
  byId("yearsNote").textContent =
    `Version 3 missed the recovery of 2009. It held about ${stocks.toFixed(0)} stocks each day, but a new position was only ` +
    `${percent(size, 0)} of the account, because prices moved a lot. Only ${percent(invested, 0)} of the money was in stocks (average of the three groups).`;
  choice(
    byId("group"),
    v3.groups.map((_, i) => `Group ${i + 1}`),
    (i) => {
      const { curves, years } = v3.groups[i];
      headline(v3.groups[i]);
      limitRulers(v3, i);
      const names = { hold: "Buy and hold", v2_rules: "Older rules (version 2)", v3: "Version 3" };
      growthChart("growth", v3.days, curves, names, {
        period: { from: "2007-10-09", to: "2009-03-09", name: "The crash" },
        onDay(day) {
          dots(byId("worth"), `$${curves.v3[day].toFixed(2)}`);
          byId("worthDay").textContent =
            `on ${v3.days[day]}. Point at the chart, or touch it, to see another week.`;
        },
      });
      yearChart("years", years, { v3: "Version 3", hold: "Buy and hold" });
    },
  );
}
