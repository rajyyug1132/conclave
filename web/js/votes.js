// Read the packed votes. report.py stores the five votes of one day in two characters:
// the first holds votes 1 to 4 in base 3, the second holds vote 5.
import { sum } from "./format.js";

export function unpack(text, day) {
  let code = text.charCodeAt(day * 2) - 35;
  const votes = [];
  for (let k = 0; k < 4; k++) {
    votes.push((code % 3) - 1);
    code = Math.floor(code / 3);
  }
  return [...votes, Number(text[day * 2 + 1]) - 1];
}

// One object for each version, with the same shape.
export function versions(data) {
  const { open_page: first, sealed_page: sealed, v2_page: second } = data;
  const joined = Object.fromEntries(
    Object.keys(first.votes).map((s) => [s, first.votes[s] + sealed.votes[s]]),
  );
  return [
    {
      name: "Version 2",
      factors: second.names,
      buy: second.buy,
      sell: second.sell,
      days: second.all_days,
      votes: second.votes,
      trades: second.trades,
    },
    {
      name: "Version 1",
      factors: data.names,
      buy: data.buy,
      sell: data.sell,
      days: [...first.all_days, ...sealed.all_days],
      votes: joined,
      trades: [...first.trades, ...sealed.trades],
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
