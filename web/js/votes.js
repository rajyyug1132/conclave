// Read the packed votes. page.py stores the five votes of one day in two characters:
// the first holds votes 1 to 4 in base 3, the second holds vote 5.
import { sum } from "./format.js";

// From -5 (red) to +5 (mint). Bright tiles need dark text.
const TILE_COLORS = [
  "#bd4a39",
  "#a34838",
  "#7f4035",
  "#5f3730",
  "#3c352f",
  "#24382f",
  "#24503d",
  "#2c7a5a",
  "#4bb088",
  "#5ccb9b",
  "#6fe3b0",
];
export const isBright = (total) => total >= 3;
export const tileStyle = (total) =>
  `background: ${TILE_COLORS[total + 5]}; color: ${isBright(total) ? "#08291c" : "#fff"}`;

export function unpack(text, day) {
  let code = text.charCodeAt(day * 2) - 35;
  const votes = [];
  for (let k = 0; k < 4; k++) {
    votes.push((code % 3) - 1);
    code = Math.floor(code / 3);
  }
  return [...votes, Number(text[day * 2 + 1]) - 1];
}

// One object for each version, with the same shape. start is the first decision that the page shows.
export function versions(data) {
  const { open_page: first, sealed_page: sealed, v2_page: second, v3: third } = data;
  const joined = Object.fromEntries(
    Object.keys(first.votes).map((s) => [s, first.votes[s] + sealed.votes[s]]),
  );
  return [
    {
      name: "Version 3",
      number: 3,
      start: { stock: "GIS", date: "2008-10-10" },
      factors: third.names,
      buy: third.buy,
      sell: third.sell,
      days: third.all_days,
      votes: third.votes,
      trades: third.trades,
      noBuy: (stock, day) => third.no_buy_reasons[third.no_buys[stock][day]],
    },
    {
      name: "Version 2",
      number: 2,
      start: { stock: "COF", date: "2026-12-11" },
      factors: second.names,
      buy: second.buy,
      sell: second.sell,
      days: second.all_days,
      votes: second.votes,
      trades: second.trades,
      noBuy(stock, day) {
        const group = second.groups.findIndex((g) => g.stocks.includes(stock));
        return second.no_buy_reasons[second.no_buys[group][day]];
      },
    },
    {
      name: "Version 1",
      number: 1,
      start: { stock: "BA", date: "2020-02-28" },
      factors: data.names,
      buy: data.buy,
      sell: data.sell,
      days: [...first.all_days, ...sealed.all_days],
      votes: joined,
      trades: [...first.trades, ...sealed.trades],
      noBuy: () => null,
    },
  ];
}

export function decide(version, stock, day) {
  const votes = unpack(version.votes[stock], day);
  const total = sum(votes);
  const date = version.days[day];
  const trade = version.trades.find((t) => t.stock === stock && t.bought <= date && t.sold > date);
  const action = total >= version.buy ? "buy" : total <= version.sell ? "sell" : trade ? "keep" : "stay out";
  return { votes, total, trade, action };
}

// All stocks on one day, with the most votes first.
export function ranking(version, day) {
  const rows = Object.keys(version.votes).map((name) => ({ name, ...decide(version, name, day) }));
  return rows.sort((a, b) => b.total - a.total || a.name.localeCompare(b.name));
}
