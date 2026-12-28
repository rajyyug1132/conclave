// Load the numbers, build the six pages, and show the page that the address names.
import { byId } from "./format.js";
import { decisions, openDecision } from "./decisions.js";
import { overview } from "./overview.js";
import { sealedTest } from "./sealed.js";
import { tradeList } from "./trades.js";
import { version1 } from "./version1.js";
import { version2 } from "./version2.js";
import { versions } from "./votes.js";

const pages = [...document.querySelectorAll(".page")];

function showPage() {
  const name = pages.some((p) => p.id === location.hash.slice(1)) ? location.hash.slice(1) : "overview";
  pages.forEach((page) => (page.hidden = page.id !== name));
  document
    .querySelectorAll(".item")
    .forEach((link) =>
      link.hash === `#${name}`
        ? link.setAttribute("aria-current", "page")
        : link.removeAttribute("aria-current"),
    );
  scrollTo(0, 0);
}

async function start() {
  const response = await fetch("data.json");
  if (!response.ok) throw new Error(response.status);
  const data = await response.json();
  const all = versions(data);
  overview(data, all[0], openDecision);
  decisions(data, all);
  tradeList(all, openDecision);
  version2(data);
  version1(data);
  sealedTest(data);
  byId("status").hidden = true;
  addEventListener("hashchange", showPage);
  showPage();
}

start().catch((error) => {
  byId("status").textContent = "The numbers did not load. Load the page again.";
  console.error(error);
});
