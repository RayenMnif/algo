// Writes the pages of the site from docs/*.md: node web/build.mjs
// They are committed, so that GitHub Pages serves them as they are and search engines can read them without running JavaScript.
import { mkdir, readFile, rm, writeFile } from "node:fs/promises";

const SITE = "https://rayenmnif.github.io/algo/", ROOT = new URL("../", import.meta.url);
const response = await fetch("https://cdn.jsdelivr.net/npm/marked@18.4.0/lib/marked.esm.js");
if (!response.ok) throw new Error(`marked : ${response.status}`);
const { Marked, Renderer } = await import(`data:text/javascript;base64,${Buffer.from(await response.text()).toString("base64")}`);

const ENTITIES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const escape = (text) => text.replace(/[&<>"]/g, (character) => ENTITIES[character]);
const plain = (html) => Object.entries(ENTITIES).reverse().reduce((text, [character, entity]) => text.replaceAll(entity, character), html.replace(/<[^>]+>/g, ""));

/** the same anchors as GitHub */
const anchor = (title) => title.toLowerCase().replace(/[^\p{L}\d_ -]/gu, "").replaceAll(" ", "-");
/** "6-tours-de-hanoï" → "tours-de-hanoi". The old addresses in docs() need the same rule. */
const slug = (anchor) => anchor.normalize("NFD").replace(/\p{M}|^\d+-/gu, "").replace(/-+/g, "-");

// These files have one page per section, in the folder of the same name. The others are together on docs.html.
const SPLIT = ["exercices", "algorithmes"];
let source; // the file being rendered

/** "langage.md#boucles" → "docs.html#boucles", from the folder of the current page */
function address(href) {
  const [, file = source, id] = href.match(/^(?:(\w+)\.md)?(?:#(.*))?$/) ?? [];
  if (/^\w+:/.test(href)) return href;
  const up = SPLIT.includes(source) ? "../" : "";
  if (!SPLIT.includes(file)) return `${up && "../docs.html"}#${id ?? file}`;
  return `${up}${file}/${id ? `${slug(id)}.html` : ""}`;
}

const marked = new Marked({ renderer: {
  heading({ tokens, depth }) {
    const html = this.parser.parseInline(tokens);
    return `<h${depth} id="${anchor(plain(html))}">${html}</h${depth}>\n`;
  },
  link(token) { return Renderer.prototype.link.call(this, { ...token, href: address(token.href) }); },
  table(token) { return `<div class="table">${Renderer.prototype.table.call(this, token)}</div>\n`; },
} });

/** a program and its result share one frame */
function render(tokens) {
  return marked.parser(tokens)
    .replace(/(<pre><code class="language-algo">.*?<\/pre>)\s*(<pre><code class="language-text">.*?<\/pre>)?/gs, (_, program, result) =>
      `<figure><div class="bar">Programme</div>${program}${result ? `<div class="bar">Résultat</div>${result}` : ""}</figure>\n`)
    .replaceAll('"language-text">Erreur', '"language-text error">Erreur');
}

const links = (items) => items.map(({ href, text, title, current }) =>
  `<a href="${href}"${title ? ' class="title"' : ""}${current ? ' aria-current="page"' : ""}>${text}</a>`).join("\n    ");

const written = [];
async function write(path, { title, description, menu, body, head = "" }) {
  const folder = path.split("/").slice(1, -1).join("/"), up = folder && "../", url = SITE + path.replace(/index\.html$/, "");
  written.push(url);
  const extra = folder === "algorithmes" ? "docs.html" : "algorithmes/"; // a phone has room for two links besides the current page
  const nav = [["", "Éditeur"], ["docs.html", "Documentation"], ["algorithmes/", "Algorithmes"], ["exercices/", "Exercices"]].map(([href, text]) =>
    `<a href="${up + href || "./"}"${href === extra ? ' class="extra"' : ""}${href === (folder ? `${folder}/` : "docs.html") ? ' aria-current="page"' : ""}>${text}</a>`);
  await writeFile(new URL(path, ROOT), `<!DOCTYPE html>
<!-- Written by web/build.mjs from docs/: edit the Markdown, not this page. -->
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escape(title)}</title>
<meta name="description" content="${escape(description)}">
<link rel="canonical" href="${url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Algo">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="${escape(title)}">
<meta property="og:description" content="${escape(description)}">
<meta property="og:url" content="${url}">
<meta property="og:image" content="${SITE}web/social.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="${up}icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="${up}common.css">
<link rel="stylesheet" href="${up}docs.css">
<script>
  // Before the page is drawn, so that a saved dark theme does not flash white.
  document.documentElement.dataset.theme = localStorage.getItem("algo-theme") ?? "light";
</script>
<script type="module" src="${up}docs.js"></script>
${head}</head>
<body>
<header>
  <a class="logo" href="${up || "./"}"><svg viewBox="8 11 294 136" role="img" aria-label="Algo"><path class="arrow" d="M93 88H17M33 72 17 88l16 16"/><path d="M50 51 64 20l40 88M136 20v88M213 56v56a26 26 0 0 1-47 15"/><circle cx="187" cy="82" r="26"/><circle cx="267" cy="82" r="26"/></svg></a>
  <nav>
    ${nav.join("\n    ")}
    <a class="github" href="https://github.com/RayenMnif/algo">GitHub</a>
    <button id="theme" class="icon" aria-label="Thème sombre" title="Changer de thème">
      <svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>
      <svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.4 1.4M17.6 17.6L19 19M5 19l1.4-1.4M17.6 6.4L19 5"/></svg>
    </button>
  </nav>
</header>
<div id="layout">
  <details id="toc"><summary>Sommaire</summary><nav aria-label="Sommaire">
    ${links(menu)}
  </nav></details>
  <main>
${body}</main>
</div>
</body>
</html>
`);
}

async function read(name) {
  source = name;
  return marked.lexer(await readFile(new URL(`docs/${name}.md`, ROOT), "utf8"));
}

/** docs.html: several files, one after the other */
async function docs(names) {
  const menu = [];
  let body = "";
  for (const name of names) {
    const html = render(await read(name));
    for (const [, depth, id, text] of html.matchAll(/<h([12]) id="(.*?)">(.*?)<\/h/g)) menu.push({ href: `#${id}`, text: escape(plain(text)), title: depth === "1" });
    body += `<article id="${name}">\n${html}</article>\n`;
  }
  await write("web/docs.html", { menu, body,
    title: "Le langage algorithmique tunisien : syntaxe et exemples | Algo",
    description: "La syntaxe de l'algorithmique enseignée au lycée en Tunisie : variables, conditions, boucles, fonctions, tableaux, enregistrements et fichiers, avec des exemples à exécuter en ligne.",
    head: `<script>
  // The exercises used to be here: docs.html?exercices#6-tours-de-hanoï
  if (new URLSearchParams(location.search).has("exercices")) {
    const [, exercise] = decodeURIComponent(location.hash).match(/^#\\d+-(.+)/) ?? [];
    location.replace("exercices/" + (exercise ? exercise.normalize("NFD").replace(/\\p{M}/gu, "").replace(/-+/g, "-") + ".html" : ""));
  }
</script>
` });
}

/** name/index.html with the introduction, then one page per section. `about` gives the title and the description of a section. */
async function split(name, { title, description, about, next }) {
  const tokens = await read(name), starts = tokens.flatMap(({ type, depth }, i) => type === "heading" && depth === 2 ? [i] : []);
  const sections = starts.map((start, i) => ({
    text: tokens[start].text, title: tokens[start].text.replace(/^\d+\. /, ""), file: `${slug(anchor(tokens[start].text))}.html`,
    tokens: tokens.slice(start + 1, starts[i + 1]),
  }));
  const menu = (current) => [{ href: "./", text: escape(tokens[0].text), title: true, current: !current },
    ...sections.map((section) => ({ href: section.file, text: escape(section.text), current: section === current }))];
  const topics = new Map(tokens.find(({ type }) => type === "table").rows.map(([link, topic]) => [link.tokens[0].text, topic.text]));

  await rm(new URL(`web/${name}/`, ROOT), { recursive: true, force: true }); // the page of a section that was renamed or removed
  await mkdir(new URL(`web/${name}/`, ROOT));
  await write(`web/${name}/index.html`, { title, description, menu: menu(), body: `<article>\n${render(tokens.slice(0, starts[0]))}</article>\n` });
  for (const [i, section] of sections.entries()) {
    const first = section.tokens.find(({ type }) => type === "paragraph"), following = sections[i + 1];
    const crumbs = [["Algo", `${SITE}web/`], [tokens[0].text, `${SITE}web/${name}/`], [section.title]];
    await write(`web/${name}/${section.file}`, {
      ...about(section.title, plain(marked.parser([first])).replace(/\s+/g, " ").trim(), topics.get(section.text)), menu: menu(section),
      body: `<article>\n<p class="crumb"><a href="./">${escape(tokens[0].text)}</a></p>\n<h1>${escape(section.title)}</h1>\n${render(section.tokens)}</article>\n`
        + (following ? `<p class="next">${next} : <a href="${following.file}">${escape(following.title)}</a></p>\n` : ""),
      head: `<script type="application/ld+json">${JSON.stringify({ "@context": "https://schema.org", "@type": "BreadcrumbList",
        itemListElement: crumbs.map(([name, item], i) => ({ "@type": "ListItem", position: i + 1, name, item })) })}</script>\n`,
    });
  }
}

await docs(["README", "langage", "fonctions"]);
await split("algorithmes", {
  title: "Algorithmes classiques en pseudo-code : tris, recherche, PGCD | Algo",
  description: "Tri par sélection, à bulles, par insertion, Shell, recherche dichotomique, PGCD, nombres premiers, bases : les algorithmes du programme tunisien, expliqués et à exécuter en ligne.",
  next: "Algorithme suivant",
  about: (title, first) => ({ title: `${title} : algorithme en pseudo-code à exécuter | Algo`, description: first }),
});
await split("exercices", {
  title: "Exercices d'algorithmique corrigés, bac informatique Tunisie | Algo",
  description: "Vingt exercices d'algorithmique et programmation du bac tunisien, section Sciences de l'informatique, avec leur correction en pseudo-code à exécuter et modifier en ligne.",
  next: "Exercice suivant",
  about: (title, first, topics) => {
    const [exam, year] = first.match(/^Bac (\d{4}), .*?\)/) ?? [];
    if (!exam) throw new Error(`${title} : la première ligne doit dire de quel bac vient l'exercice`);
    return { title: `${title} : exercice corrigé, bac informatique ${year} | Algo`,
      description: `${exam} : ${topics}. Énoncé, correction en pseudo-code tunisien et programme à exécuter en ligne.` };
  },
});

await writeFile(new URL("sitemap.xml", ROOT), `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${[`${SITE}web/`, ...written].map((url) => `  <url><loc>${url}</loc></url>`).join("\n")}
</urlset>
`);
console.log(`${written.length} pages`);
