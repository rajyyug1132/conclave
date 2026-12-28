// A number made of dots, like an old price board. The hidden dots stay visible, but weak.
const LETTERS = {
  0: "01110 10001 10011 10101 11001 10001 01110",
  1: "00100 01100 00100 00100 00100 00100 01110",
  2: "01110 10001 00001 00110 01000 10000 11111",
  3: "11111 00010 00100 00010 00001 10001 01110",
  4: "00010 00110 01010 10010 11111 00010 00010",
  5: "11111 10000 11110 00001 00001 10001 01110",
  6: "00110 01000 10000 11110 10001 10001 01110",
  7: "11111 00001 00010 00100 01000 01000 01000",
  8: "01110 10001 10001 01110 10001 10001 01110",
  9: "01110 10001 10001 01111 00001 00010 01100",
  $: "00100 01111 10100 01110 00101 11110 00100",
  ".": "0 0 0 0 0 0 1",
};

// The columns of the text, each with seven dots: "1" is on.
function columns(text) {
  return [...text].flatMap((letter) => {
    const rows = LETTERS[letter].split(" ");
    const own = [...rows[0]].map((_, x) => rows.map((row) => row[x]).join(""));
    return [...own, "0000000"];
  });
}

export function dots(element, text) {
  const on = columns(text).slice(0, -1);
  if (element.childElementCount !== 1 || element.dataset.columns !== `${on.length}`) {
    const circles = on.flatMap((_, x) =>
      [0, 1, 2, 3, 4, 5, 6].map((y) => `<circle cx="${x + 0.5}" cy="${y + 0.5}" r="0.37"/>`),
    );
    element.innerHTML = `<svg viewBox="0 0 ${on.length} 7" role="img">${circles.join("")}</svg>`;
    element.dataset.columns = on.length;
  }
  const svg = element.firstElementChild;
  svg.setAttribute("aria-label", text);
  [...on.join("")].forEach((dot, i) => svg.children[i].classList.toggle("on", dot === "1"));
}
