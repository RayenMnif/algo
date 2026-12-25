// What the pages written by build.mjs do in the browser: colours, "Essayer" links and the menu.
import { highlight } from "./common.js";

const toc = document.getElementById("toc"), menu = toc.querySelector("nav");

for (const code of document.querySelectorAll("figure .language-algo")) {
  const text = code.textContent.trimEnd(), link = document.createElement("a");
  link.href = `${new URL("./", import.meta.url)}#${new URLSearchParams({ code: text, entrees: "" })}`;
  link.target = "_blank";
  link.textContent = "Essayer";
  code.closest("figure").querySelector(".bar").append(link);
  code.replaceChildren(...highlight(text));
}

function markCurrent() {
  const titles = [...document.querySelectorAll("main :is(h1, h2)")];
  const current = titles.findLast((title) => title.getBoundingClientRect().top < 100) ?? titles[0];
  for (const link of menu.children) link.ariaCurrent = decodeURIComponent(link.hash) === `#${current.id}` ? "true" : null;
}
// Only docs.html has a menu of its own sections, the other menus lead to other pages.
if (menu.querySelector('[href^="#"]')) {
  document.onscroll = markCurrent;
  markCurrent();
}

// The menu is always open on a wide screen, and folds after each choice on a phone.
const wide = matchMedia("(min-width: 56rem)");
wide.onchange = () => { toc.open = wide.matches; };
wide.onchange();
menu.onclick = wide.onchange;
