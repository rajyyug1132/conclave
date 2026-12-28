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
// first: the text beside each name. It is there before we measure, because it can start a new line.
function prepare(element, title, series = [], first = () => "") {
  const items = series.map(
    (s) => `<span><i style="background:${s.color}"></i>${s.name} <b>${first(s)}</b></span>`,
  );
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

// A value on a dark pill, with its middle at x and y.
function pill(x, y, text, color) {
  const width = text.length * 7.8 + 18;
  const box = tag("rect", {
    x: x - width / 2,
    y: y - 12,
    width,
    height: 24,
    rx: 12,
    class: "pill",
    stroke: color,
  });
  return box + tag("text", { x, y: y + 4.5, "text-anchor": "middle", class: "on-pill" }, text);
}

// A period with a name, and the value of the first and the last line at its end.
function markPeriod({ from, to, name }, days, lines, x, y, floor) {
  const [a, b] = [from, to].map((date) => days.findIndex((d) => d >= date));
  const band = tag("rect", { x: x(a), y: 0, width: x(b) - x(a), height: floor, class: "period" });
  const values = [lines[0], lines.at(-1)].map(({ values, color }, k) =>
    pill(x(b), y(values[b]) + (k ? -22 : -20), `$${values[b].toFixed(2)}`, color),
  );
  const [low, high] = [Math.min, Math.max].map((f) => f(...lines.flatMap((l) => l.values)));
  const onGrid = scaleValues(low, high).some((v) => Math.abs(y(v) - 30) < 12);
  return [band, tag("text", { x: x(a) + 8, y: onGrid ? 54 : 34 }, name), values.join("")];
}

// lines: [{ name, color, values, width, fill }], one value for each day.
// period: { from, to, name }. onDay: called with the number of the day under the pointer.
export function lineChart(element, days, lines, { period, onDay } = {}) {
  keepDrawn(element, () => {
    const title = `${lines.map((l) => l.name).join(", ")} over time`;
    const { svg, width, height } = prepare(element, title, lines, (l) => `$${l.values.at(-1).toFixed(2)}`);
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
    const shade = (offset, opacity) =>
      tag("stop", { offset, "stop-color": lines.at(-1).color, "stop-opacity": opacity });
    const fade = tag(
      "linearGradient",
      { id: `${element.id}Fill`, x1: 0, y1: 0, x2: 0, y2: 1 },
      shade(0, 0.38) + shade(1, 0),
    );
    const area = (l) => `M${x(0)} ${floor}L${points(l.values)}L${x(last)} ${floor}Z`;
    const fills = lines
      .filter((l) => l.fill)
      .map((l) => tag("path", { d: area(l), fill: `url(#${element.id}Fill)` }));
    const curves = lines.map((l) =>
      tag("path", { d: `M${points(l.values)}`, fill: "none", stroke: l.color, "stroke-width": l.width || 2 }),
    );
    const dots = lines.map((l) => tag("circle", { r: 4, fill: l.color }));
    const pointer = tag("g", {}, line(0, 0, 0, floor, "var(--text)") + label(0, 12, "") + dots.join(""));
    const [band = "", name = "", values = ""] = period ? markPeriod(period, days, lines, x, y, floor) : [];
    svg.innerHTML = [
      tag("defs", {}, fade),
      band,
      ...grid,
      ...years,
      ...fills,
      ...curves,
      name,
      values,
      pointer,
    ].join("");

    followPointer(element, svg, { days, lines, x, y, left, right, onDay });
  });
}

// Show the day and the values under the pointer. Without a pointer, the legend shows the last day.
function followPointer(element, svg, { days, lines, x, y, left, right, onDay = () => {} }) {
  const last = days.length - 1;
  const group = svg.querySelector("g:last-of-type");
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
    onDay(i);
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
    const read = (one, i) => `${format(one.values[i])} in ${labels[i]}`;
    const start = (one) => read(one, labels.length - 1);
    const { svg, width, height } = prepare(element, title, series, start);
    const all = series.flatMap((s) => s.values);
    const high = Math.max(...all, 0);
    const low = Math.min(...all, 0);
    const top = 22;
    const floor = height - (low < 0 ? 46 : 28); // space for the years, and for the numbers of a loss
    const y = (v) => top + ((high - v) / (high - low)) * (floor - top);
    const room = width / labels.length;
    const bar = Math.min(34, (room - 14) / series.length);

    const drawn = labels.flatMap((name, i) => {
      const start = room * i + (room - bar * series.length) / 2;
      const bars = series.map((s, k) => {
        const value = s.values[i];
        const from = y(Math.max(value, 0));
        const size = Math.max(2, Math.abs(y(value) - y(0)));
        const box = { x: start + bar * k + 2, width: bar - 4 };
        const round = (length) => Math.min(box.width / 2, length / 2);
        const track = tag("rect", { ...box, y: top, height: floor - top, rx: box.width / 2, class: "track" });
        const shape = tag("rect", { ...box, y: from, height: size, rx: round(size), fill: s.color });
        const number = label(
          box.x + box.width / 2,
          value < 0 ? from + size + 15 : from - 6,
          format(value),
          "middle",
        );
        return track + shape + (bar >= 28 ? number : "");
      });
      return [...bars, label(room * (i + 0.5), height - 4, name, "middle")];
    });
    svg.innerHTML = drawn.join("") + line(0, y(0), width, y(0), "var(--soft)");

    const show = (i) =>
      element.querySelectorAll(".legend b").forEach((b, k) => (b.textContent = read(series[k], i)));
    svg.onpointermove = svg.onpointerdown = (event) => {
      const at = (event.clientX - svg.getBoundingClientRect().left) / room;
      show(Math.min(labels.length - 1, Math.max(0, Math.floor(at))));
    };
    svg.onpointerleave = () => show(labels.length - 1);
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
        rx: 2,
        fill: color(total),
      }),
    );
    const level = line(0, y(buy), end, y(buy), "var(--text)", { "stroke-dasharray": "4 4" });
    svg.innerHTML = bars.join("") + level + label(width, y(buy) + 4, `buy +${buy}`, "end");
  });
}
