// Three small charts, drawn as SVG. A chart draws itself again when its size changes.
const observer = new ResizeObserver((entries) => {
  entries.forEach(({ target }) => target.clientWidth && target.draw());
});

function keepDrawn(element, draw) {
  element.draw = draw;
  observer.observe(element);
  if (element.clientWidth) draw(); // a hidden page draws later, when it opens
}

// tag("line", { x1: 0 }) gives <line x1="0"></line>
function tag(name, attributes, content = "") {
  const list = Object.entries(attributes).map(([key, value]) => `${key}="${value}"`);
  return `<${name} ${list.join(" ")}>${content}</${name}>`;
}

const line = (x1, y1, x2, y2, stroke, more) => tag("line", { x1, y1, x2, y2, stroke, ...more });
const label = (x, y, text, anchor = "start") => tag("text", { x, y, "text-anchor": anchor }, text);

// Put a legend and an empty drawing in the element, and give back the drawing and its size.
function prepare(element, title, series = []) {
  const items = series.map((s) => `<span><i style="background:${s.color}"></i>${s.name} <b></b></span>`);
  const legend = series.length ? `<div class="legend">${items.join("")}</div>` : "";
  element.innerHTML = legend + tag("svg", { role: "img", "aria-label": title });
  const svg = element.querySelector("svg");
  return { svg, width: svg.clientWidth, height: svg.clientHeight };
}

// Round values for the vertical scale, for example 1.00, 1.20, 1.40.
function scaleValues(low, high) {
  const rough = (high - low) / 5;
  const power = 10 ** Math.floor(Math.log10(rough));
  const step = power * [1, 2, 2.5, 5, 10].find((m) => m * power >= rough);
  const values = [];
  for (let v = Math.ceil(low / step) * step; v <= high + 1e-9; v += step) values.push(v);
  return values;
}

// The first day of each year; on a small screen, not every year.
function yearStarts(days, width) {
  const starts = days
    .map((_, i) => i)
    .filter((i) => i === 0 || days[i].slice(0, 4) !== days[i - 1].slice(0, 4));
  const every = Math.ceil(starts.length / (width / 70));
  return starts.filter((_, k) => k % every === 0);
}

// lines: [{ name, color, values, width, fill }], one value for each day.
export function lineChart(element, days, lines) {
  keepDrawn(element, () => {
    const title = `${lines.map((l) => l.name).join(", ")} over time`;
    const { svg, width, height } = prepare(element, title, lines);
    const left = 46;
    const right = width - 6;
    const floor = height - 26;
    const last = days.length - 1;
    const all = lines.flatMap((l) => l.values);
    const low = Math.min(...all);
    const high = Math.max(...all);
    const x = (i) => left + (i / last) * (right - left);
    const y = (v) => 8 + ((high - v) / (high - low)) * (floor - 14);
    const points = (values) => values.map((v, i) => `${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join("L");

    const grid = scaleValues(low, high).map(
      (v) => line(left, y(v), width, y(v), "var(--line)") + label(0, y(v) + 4, `$${v.toFixed(2)}`),
    );
    const years = yearStarts(days, width).map((i) => label(x(i), height - 4, days[i].slice(0, 4)));
    const area = (l) => `M${x(0)} ${floor}L${points(l.values)}L${x(last)} ${floor}Z`;
    const fills = lines
      .filter((l) => l.fill)
      .map((l) => tag("path", { d: area(l), fill: l.color, opacity: 0.12 }));
    const curves = lines.map((l) =>
      tag("path", { d: `M${points(l.values)}`, fill: "none", stroke: l.color, "stroke-width": l.width || 2 }),
    );
    const dots = lines.map((l) => tag("circle", { r: 4, fill: l.color }));
    const pointer = tag("g", {}, line(0, 0, 0, floor, "var(--soft)") + label(0, 12, "") + dots.join(""));
    svg.innerHTML = [...grid, ...years, ...fills, ...curves, pointer].join("");

    followPointer(element, svg, { days, lines, x, y, left, right });
  });
}

// Show the day and the values under the pointer. Without a pointer, the legend shows the last day.
function followPointer(element, svg, { days, lines, x, y, left, right }) {
  const last = days.length - 1;
  const group = svg.querySelector("g");
  const text = group.querySelector("text");
  const show = (i, visible) => {
    const values = lines.map((l) => l.values[i]);
    element.querySelectorAll(".legend b").forEach((b, k) => (b.textContent = `$${values[k].toFixed(2)}`));
    group.setAttribute("visibility", visible ? "visible" : "hidden");
    group.setAttribute("transform", `translate(${x(i)} 0)`);
    group.querySelectorAll("circle").forEach((c, k) => c.setAttribute("cy", y(values[k])));
    const nearRight = x(i) > right - 100;
    text.setAttribute("x", nearRight ? -8 : 8);
    text.setAttribute("text-anchor", nearRight ? "end" : "start");
    text.textContent = days[i];
  };
  svg.onpointermove = (event) => {
    const share = (event.clientX - svg.getBoundingClientRect().left - left) / (right - left);
    show(Math.round(Math.min(1, Math.max(0, share)) * last), true);
  };
  svg.onpointerleave = () => show(last, false);
  show(last, false);
}

// series: [{ name, color, values }], one value for each label.
export function barChart(element, labels, series, format) {
  keepDrawn(element, () => {
    const title = `${series.map((s) => s.name).join(", ")} for each year`;
    const { svg, width, height } = prepare(element, title, series);
    const all = series.flatMap((s) => s.values);
    const high = Math.max(...all, 0);
    const low = Math.min(...all, 0);
    const below = low < 0 ? 40 : 26; // space for the years, and for the numbers of a loss
    const y = (v) => 18 + ((high - v) / (high - low)) * (height - 18 - below);
    const room = width / labels.length;
    const bar = Math.min(38, (room - 20) / series.length);

    const drawn = labels.flatMap((name, i) => {
      const start = room * i + (room - bar * series.length) / 2;
      const bars = series.map((s, k) => {
        const value = s.values[i];
        const top = y(Math.max(value, 0));
        const size = Math.max(1, Math.abs(y(value) - y(0)));
        const left = start + bar * k;
        const number = label(left + bar / 2, value < 0 ? top + size + 14 : top - 5, format(value), "middle");
        const box = tag("rect", { x: left + 1, y: top, width: bar - 2, height: size, rx: 3, fill: s.color });
        return box + (bar >= 28 ? number : "");
      });
      return [...bars, label(room * (i + 0.5), height - 4, name, "middle")];
    });
    svg.innerHTML = drawn.join("") + line(0, y(0), width, y(0), "var(--soft)");
  });
}

// Total votes for each day, with the buy level as a dashed line.
export function voteChart(element, totals, buy, color) {
  keepDrawn(element, () => {
    const { svg, width, height } = prepare(element, "Total votes for each day");
    const end = width - 48;
    const step = end / totals.length;
    const y = (v) => ((5 - v) / 10) * (height - 8) + 4;
    const bars = totals.map((total, i) =>
      tag("rect", {
        x: i * step,
        y: Math.min(y(total), y(0)),
        width: Math.max(1, step - 2),
        height: Math.max(2, Math.abs(y(total) - y(0))),
        fill: color(total),
      }),
    );
    const level = line(0, y(buy), end, y(buy), "var(--text)", { "stroke-dasharray": "4 4" });
    svg.innerHTML = bars.join("") + level + label(width, y(buy) + 4, `buy +${buy}`, "end");
  });
}
