// Scales made of ticks: a half circle, and a straight ruler. Each tick is one step of the scale.

// colors: one CSS color for each tick, or null for an empty tick.
// mark: the place of the white line, from 0 to 1, for example a limit.
export function ruler(colors, mark = null, every = 10) {
  const ticks = colors.map((color, i) => {
    const tall = i % every === 0 ? ' class="tall"' : "";
    return `<i${tall}${color ? ` style="background:${color}"` : ""}></i>`;
  });
  const line = mark === null ? "" : `<b style="left:${(mark * 100).toFixed(2)}%"></b>`;
  return `<div class="ruler" aria-hidden="true">${ticks.join("")}${line}</div>`;
}

// A list of colors: parts are [end of the part, color], from the left.
export function parts(count, ...list) {
  return Array.from({ length: count }, (_, i) => {
    const at = i / (count - 1);
    const found = list.find(([end]) => at <= end + 1e-9);
    return found ? found[1] : null;
  });
}

// A half circle with 101 ticks, one for each percent. The ticks between the value and the line are missing.
export function gauge(element, { value, need, center, note }) {
  const point = (percent, radius) => {
    const angle = Math.PI * (1 - percent / 100);
    return `${(160 + radius * Math.cos(angle)).toFixed(2)} ${(152 - radius * Math.sin(angle)).toFixed(2)}`;
  };
  const ticks = Array.from({ length: 101 }, (_, i) => {
    const kind = i <= value * 100 ? "full" : i <= need * 100 ? "missing" : "";
    const inner = i % 10 === 0 ? 112 : 122;
    return `<path class="${kind}" d="M${point(i, 140)}L${point(i, inner)}"/>`;
  });
  const line = `<path class="need" d="M${point(need * 100, 146)}L${point(need * 100, 104)}"/>`;
  element.innerHTML = `<svg viewBox="0 0 320 166" role="img" aria-label="${center} ${note}">
    ${ticks.join("")}${line}
    <text x="160" y="122" class="big">${center}</text>
    <text x="160" y="148" class="under">${note}</text>
  </svg>`;
}
