// The sealed test of version 1: the prediction first, then the result.
import { byId, COLORS, mark, percent } from "./format.js";
import { lineChart } from "./charts.js";

const time = (text) => `${text.slice(11, 16)} UTC`;

function open(data) {
  const { sealed, sealed_page: page, seal } = data;
  const { main, hold, shuffle } = sealed;
  const correct = [main.drawdown > hold.drawdown, shuffle.all_five_drop >= 0.9, main.yearly < hold.yearly];
  byId("sealBefore").hidden = true;
  byId("sealAfter").hidden = false;
  byId("sealedText").textContent =
    `It made ${percent(main.yearly)} per year, and buy and hold made ${percent(hold.yearly)}. ` +
    `The worst drop was almost the same: ${percent(-main.drawdown)} against ${percent(-hold.drawdown)}. ` +
    "Without the seal, we would have believed it.";
  const margin = ((main.drawdown - hold.drawdown) * 100).toFixed(1);
  const notes = correct.map((yes) => (yes ? "Correct" : "Wrong"));
  notes[0] += `, but only by ${margin} points`;
  byId("sealedChecks").innerHTML = seal.prediction
    .map((text, i) => `<li>${mark(correct[i] ? 1 : -1)}<span>${text}<small>${notes[i]}</small></span></li>`)
    .join("");
  lineChart(byId("sealedChart"), page.days, [
    { name: "Buy and hold", color: COLORS.hold, values: page.hold },
    { name: "Version 1", color: COLORS.v1, values: page.switches["11111"].curve, width: 3, fill: true },
  ]);
  byId("sealAfter").focus({ preventScroll: true });
}

export function sealedTest(data) {
  byId("predictions").innerHTML = data.seal.prediction.map((text) => `<li>${text}</li>`).join("");
  const { frozen_at: frozen, settings, code } = data.seal;
  const steps = [
    [
      frozen,
      `Rules frozen. Fingerprints: <code>${settings}</code> (settings) and <code>${code}</code> (code)`,
    ],
    ["2026-12-27T15:09", "Seal published on Vercel. The time stamp is in our account"],
    [data.sealed.opened_at, "Prices downloaded, and the test run one time"],
  ];
  byId("sealSteps").innerHTML = steps
    .map(([when, text]) => `<li><b>${time(when)}</b><span>${text}</span></li>`)
    .join("");
  byId("envelope").addEventListener("click", () => open(data));
}
