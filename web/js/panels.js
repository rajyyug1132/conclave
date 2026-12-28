// Parts that the pages of version 2 and version 3 both use.
import { byId, COLORS, mark, percent } from "./format.js";
import { barChart, lineChart } from "./charts.js";

// rows: [name, value, note]
export function figures(id, rows) {
  byId(id).innerHTML = rows
    .map(([name, value, note]) => `<div><dt>${name}</dt><dd>${value}<small>${note}</small></dd></div>`)
    .join("");
}

// rows: [good or not, text, note]
export function checks(id, rows) {
  byId(id).innerHTML = rows
    .map(([good, text, note]) => `<li>${mark(good ? 1 : -1)}<span>${text}<small>${note}</small></span></li>`)
    .join("");
}

export function table(id, head, rows) {
  const line = (cells, tag) => `<tr>${cells.map((cell) => `<${tag}>${cell}</${tag}>`).join("")}</tr>`;
  byId(id).innerHTML = line(head, "th") + rows.map((cells) => line(cells, "td")).join("");
}

// curves: { v3: [...], hold: [...] }. The last name is the main line.
export function growthChart(id, days, curves, names, options) {
  const keys = Object.keys(names);
  const lines = keys.map((key, i) => {
    const main = i === keys.length - 1;
    return { name: names[key], color: COLORS[key], values: curves[key], width: main ? 3 : 2, fill: main };
  });
  lineChart(byId(id), days, lines, options);
}

// years: { v3: { 2007: 0.1 }, hold: {...} }
export function yearChart(id, years, names) {
  const labels = Object.keys(Object.values(years)[0]);
  const series = Object.entries(names).map(([key, name]) => ({
    name,
    color: COLORS[key],
    values: labels.map((year) => years[key][year]),
  }));
  barChart(byId(id), labels, series, (value) => percent(value, 0));
}
