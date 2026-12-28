// Small helpers that all pages use.
export const byId = (id) => document.getElementById(id);
export const percent = (value, digits = 1) => `${(value * 100).toFixed(digits)}%`;
export const signed = (value) => (value > 0 ? `+${value}` : `${value}`);
export const sum = (values) => values.reduce((a, b) => a + b, 0);
export const capital = (text) => text[0].toUpperCase() + text.slice(1);

// The version that a page shows has the bright color, and the older one is violet.
export const COLORS = {
  v3: "var(--lime)",
  v2: "var(--lime)",
  v2_rules: "var(--violet)",
  v1: "var(--violet)",
  hold: "var(--peach)",
};
const VOTE_COLORS = { 1: "var(--lime)", 0: "#7f8696", "-1": "var(--coral)" };
const MARKS = { 1: ["yes", "M4 12l5 5L20 6"], 0: ["zero", "M5 12h14"], "-1": ["no", "M6 6l12 12M18 6L6 18"] };

export function mark(vote) {
  const [name, path] = MARKS[vote];
  return `<svg class="mark ${name}" viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg>`;
}

// Five small bars: one for each vote.
export function pips(votes, dark = false) {
  const color = (v) => (dark ? `rgba(16,24,4,${v === 0 ? 0.28 : v > 0 ? 0.9 : 0.5})` : VOTE_COLORS[v]);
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
