// The measured value behind each vote. fivevotes/values.py writes it with the same rules.
const files = {};

export async function loadValues(number) {
  files[number] ??= fetch(`values_${number}.json`).then((response) => {
    if (!response.ok) throw new Error(response.status);
    return response.json();
  });
  return files[number];
}

const plus = (v) => (v >= 0 ? "+" : "");
const FORMATS = {
  percent: (v) => (Math.abs(v) < 10 ? `${plus(v)}${(v * 100).toFixed(2)}%` : `${plus(v) || "-"}999% or more`),
  share: (v) => `${(v * 100).toFixed(1)}%`,
  number: (v) => `${plus(v)}${v.toFixed(2)}`,
  times: (v) => `${v.toFixed(2)} times`,
  count: (v) => `${v}`,
};

// For example: { value: "-13.24%", label: "price against its 200-day average", plus: "above +2%", ... }
export function valueOf(file, stock, name, k, day) {
  const measure = file.measures[name];
  const saved = file.stocks[stock][k][day];
  const number = saved === null ? null : saved / file.steps[measure.kind];
  const value = number === null ? "no data" : FORMATS[measure.kind](number);
  return { ...measure, number, value };
}
