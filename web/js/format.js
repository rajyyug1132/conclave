// Small helpers that all pages use.
export const byId = (id) => document.getElementById(id);
export const percent = (value, digits = 1) => `${(value * 100).toFixed(digits)}%`;
export const signed = (value) => (value > 0 ? `+${value}` : `${value}`);
export const sum = (values) => values.reduce((a, b) => a + b, 0);
export const capital = (text) => text[0].toUpperCase() + text.slice(1);

// The version that a page shows is mint, and the older one is steel.
export const COLORS = {
  v3: "var(--mint)",
  v2: "var(--mint)",
  v2_rules: "var(--steel)",
  v1: "var(--steel)",
  hold: "var(--brass)",
};
const VOTE_COLORS = { 1: "#6fe3b0", 0: "#7d9488", "-1": "#ff8b78" };
const MARKS = { 1: ["yes", "M4 12l5 5L20 6"], 0: ["zero", "M5 12h14"], "-1": ["no", "M6 6l12 12M18 6L6 18"] };

export function mark(vote) {
  const [name, path] = MARKS[vote];
  return `<svg class="mark ${name}" viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg>`;
}

// Five small bars: one for each vote.
export function pips(votes, dark = false) {
  const color = (v) => (dark ? `rgba(8,25,18,${v === 0 ? 0.28 : v > 0 ? 0.9 : 0.5})` : VOTE_COLORS[v]);
  return `<span class="pips">${votes.map((v) => `<i style="background:${color(v)}"></i>`).join("")}</span>`;
}

// A row of buttons where one is selected.
export function choice(element, names, onSelect) {
  element.innerHTML = names.map((name) => `<button aria-pressed="false">${name}</button>`).join("");
  const buttons = [...element.children];
  const select = (index) => {
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", i === index));
    onSelect(index);
  };
  buttons.forEach((button, i) => button.addEventListener("click", () => select(i)));
  select(0);
  return select;
}
