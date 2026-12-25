// Shared by the editor (index.html) and the pages of build.mjs (docs.js).
const theme = document.getElementById("theme"), root = document.documentElement;
theme.ariaPressed = root.dataset.theme === "dark";
theme.onclick = () => {
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
  theme.ariaPressed = root.dataset.theme === "dark";
  localStorage.setItem("algo-theme", root.dataset.theme);
};

// The same as fold() in src/algo/lexer.py: no capitals, accents or separators.
const folded = new Map(); // the same words come back at each key
function fold(word) {
  if (!folded.has(word)) folded.set(word, word.normalize("NFD").toLowerCase().replace(/[^a-z0-9]/g, ""));
  return folded.get(word);
}
const KEYWORDS = new Set(("algorithme fonction procedure debut fin si sinon sinonsi alors finsi selon finselon tant que tantque faire "
  + "fintantque repeter jusqua pour de finpour pas retourner div mod et ou non appartient dans autres vrai faux nulle").split(" "));
const TYPES = new Set(("entier entiers reel reels chaine chaines caractere caracteres booleen booleens octet octets "
  + "tableau matrice lignes colonnes enregistrement fichier texte").split(" "));
// "Fin Tant que" is one word, as in the lexer
const TOKEN = /(?<comment>#.*)|(?<word>(?:fin[ \t]+tant[ \t]+que|(?:fin|sinon)[ \t]+si|fin[ \t]+(?:pour|selon|tantque)|tant[ \t]+que)(?![\p{L}\d_])|[\p{L}_][\p{L}\d_'’]*)|(?<string>"[^"\n]*"?|'[^'\n]*'?)|(?<number>\d+(\.\d+)?)/giu;

function kindOf(word, next) {
  const folded = fold(word);
  if (KEYWORDS.has(folded) || word === "à") return "keyword";
  if (TYPES.has(folded) || word === "Tab" || word === "Mat") return "type";
  return next === "(" ? "call" : "";
}

/** the parts of a program, coloured, ready for replaceChildren() */
export function highlight(text) {
  const parts = [];
  let end = 0;
  for (const { 0: token, index, groups } of text.matchAll(TOKEN)) {
    const span = document.createElement("span");
    span.className = groups.word ? kindOf(token, text[index + token.length])
      : groups.comment ? "comment" : groups.string ? "string" : "number";
    span.textContent = token;
    parts.push(text.slice(end, index), span);
    end = index + token.length;
  }
  return [...parts, text.slice(end)];
}

// What the editor suggests, the most useful first. {x} is a part to fill in: Tab goes from one to the next.
const SUGGESTIONS = ["Écrire(x)", "Écrire_nl(x)", "Si {condition} Alors\n    {}\nFin Si", "Sinon Si {condition} Alors\n    {}", "Sinon",
  "Selon {x}\n    {1} : {}\n    Sinon {}\nFin Selon", "Pour {i} de {0} à {n - 1} Faire\n    {}\nFin Pour",
  "Tant que {condition} Faire\n    {}\nFin Tant que", "Répéter\n    {}\nJusqu'à {condition}", "Algorithme {Nom}\nDébut\n    {}\nFin",
  "Fonction {Nom}({x : Entier}) : {Entier}\nDébut\n    {}\nFin", "Procédure {Nom}({x : Entier})\nDébut\n    {}\nFin",
  "Lire(x)", "Lire_ligne(fichier, ligne)", "Alors", "Faire", "Fin Si", "Fin Pour", "Fin Tant que", "Fin Selon", "Début", "Jusqu'à", "Fin", "Retourner",
  "Appartient", "Autres", "vrai", "faux", "Entier", "Réel", "Chaîne", "Caractère", "Booléen", "Tableau de", "lignes", "colonnes", "Fichier de",
  "Texte", "Enregistrement\n    {champ : Entier}\nFin", "Ouvrir(chemin, fichier, mode)", "Fermer(fichier)", "Fin_fichier(fichier)", "Long(ch)",
  "Pos(ch1, ch2)", "Majus(ch)", "Sous_chaîne(ch, d, f)", "Effacer(ch, d, f)", "Valeur(ch)", "Estnum(ch)", "Convch(x)", "Ord(c)", "Chr(d)",
  "Arrondi(x)", "Racine_carré(x)", "Ln(x)", "Ent(x)", "Abs(x)", "Aléa(a, b)"];

/** a suggestion: `detail` is a reminder shown after the label, `insert` is what the editor writes */
const word = (label, kind = TYPES.has(fold(label.split(" ")[0])) ? "type" : "keyword") => ({ label, detail: "", insert: label, kind });
function call(signature) {
  const [label, args] = signature.split(/(?=\()/);
  return { label, detail: args, insert: `${label}({}){}`, kind: "call" };
}
const block = (insert) => ({ label: insert.match(/^(Sinon Si|Tant que|\S+)/)[0], insert, kind: "block",
  detail: `… ${insert.split("\n").at(-1).replace(/\{.*?\}/g, "").trim()}` });
const ITEMS = SUGGESTIONS.map((text) => text.includes("{") ? block(text) : text.includes("(") ? call(text) : word(text));
const KNOWN = new Set([...KEYWORDS, ...TYPES, ...ITEMS.map(({ label }) => fold(label))]);

/** where the typed letters are in a label, in the same order, from the start of one of its words ("fpo": Fin Pour), or null */
function match(typed, label) {
  for (const { index } of label.matchAll(/(?<![\p{L}\d])\p{L}/gu)) {
    const marks = [];
    if (typed && fold(label[index]) !== typed[0]) continue;
    for (let i = index; i < label.length && marks.length < typed.length; i++) if (fold(label[i]) === typed[marks.length]) marks.push(i);
    if (marks.length === typed.length) return marks;
  }
  return null;
}

const NAME = "[\\p{L}_][\\p{L}\\d_]*";
const CLOSERS = { si: "finsi", selon: "finselon", pour: "finpour", tantque: "fintantque", repeter: "jusqua" };
const BODIES = ["algorithme", "fonction", "procedure"];
const ACTIONS = ["ecrire", "ecrirenl", "lire", "lireligne", "ouvrir", "fermer"]; // the built-in calls that return nothing

/** the names that the caret can use, the last ones first, and the blocks open at the caret */
function read(text, start, caret) {
  const types = new Set([...text.matchAll(new RegExp(`^[ \\t]*(${NAME})[ \\t]*=[ \\t]*(?:tableau|matrice|enregistrement|fichier)`, "gimu"))].map(([, name]) => name));
  const before = [], after = [];
  let blocks = [], open, previous = "";
  // ends the last block of these kinds, and the ones left open inside it
  const close = (kinds) => { const at = blocks.findLastIndex(({ kind }) => kinds.includes(kind)); if (at >= 0) blocks = blocks.slice(0, at); };
  for (const { 0: name, index, groups } of text.matchAll(TOKEN)) {
    if (index >= start) open ??= blocks;
    if (!groups.word || index >= start && index < caret) continue;
    const word = fold(name), closed = Object.keys(CLOSERS).find((kind) => CLOSERS[kind] === word);
    if (BODIES.includes(word)) blocks = [{ kind: word }]; // they are never inside another block
    else if (closed) close([closed]);
    else if (word === "fin") close([...BODIES, "enregistrement"]);
    else if (Object.hasOwn(CLOSERS, word) || word === "debut" || word === "enregistrement") blocks = [...blocks, { kind: word }];
    else if (["alors", "faire", "sinonsi"].includes(word) && blocks.length) blocks = [...blocks.slice(0, -1), { ...blocks.at(-1), begun: word !== "sinonsi" }];
    else if (!KNOWN.has(word) && kindOf(name) !== "keyword") {
      const args = text[index + name.length] === "(" && text.slice(index + name.length).match(/^\([^)\n]*\)?/)[0];
      const declared = ["fonction", "procedure"].includes(previous) && previous;
      const scope = !declared && ["fonction", "procedure"].includes(blocks[0]?.kind) ? blocks[0] : null;
      (index < start ? before : after).push({ name, args, declared, scope });
    }
    previous = word;
  }
  open ??= blocks;
  const names = new Map(); // by exact spelling: n and N are two variables
  for (const found of [...after.reverse(), ...before]) {
    if (found.scope && found.scope !== open[0]) continue; // a variable of another function
    const old = names.get(found.name);
    names.delete(found.name); // to put it at the end: the last one used is the most useful
    names.set(found.name, old?.declared ? old : found);
  }
  return { open, names: [...names.values()].reverse().map(({ name, args, declared }) => ({
    ...!args ? word(name, types.has(name) ? "type" : "name") : call(name + (declared ? args.replace(/\s*:[^,)]*/g, "") : "(…)")), use: declared })) };
}

/** the same length without the words in quotes and in comments: "p : " declares nothing there */
const plain = (text) => text.replace(TOKEN, (token, ...rest) => rest.at(-1).word || rest.at(-1).number ? token : token.replace(/[^"'#]/g, " "));

/** the fields of the record before the dot, or of all the records when its type is not known */
function fieldsIn(text, dot) {
  text = plain(text);
  const lines = new RegExp(`(${NAME})\\s*=\\s*Enregistrement\\b(.*?)\\bFin\\b`, "gisu"), records = new Map(), types = new Map();
  for (const [, name, fields] of text.matchAll(lines)) records.set(fold(name), fields);
  for (const [, name, type] of text.matchAll(new RegExp(`^[ \\t]*(${NAME})[ \\t]*=([^\\n#]*)`, "gmu"))) types.set(fold(name), type);
  // the type of T is written after "T :", and the one of its cells comes last: "Tableau de 10 Élève"
  const last = (type) => fold(type?.match(new RegExp(`${NAME}(?=\\s*$)`, "u"))?.[0] ?? "");
  const owner = fold(text.slice(0, dot).match(new RegExp(`(${NAME})\\s*(\\[[^\\]]*\\]\\s*)?$`, "u"))?.[1] ?? "");
  let type = "";
  for (const { 1: names, 2: written, index } of text.matchAll(new RegExp(`(${NAME}(?:\\s*,\\s*@?${NAME})*)\\s*:\\s*([^\\n,)#]*)`, "gu")))
    if (names.split(/[\s,@]+/).some((name) => fold(name) === owner) && (!type || index < dot)) type = last(written);
  for (let i = 0; i < 9 && !records.has(type) && types.has(type); i++) type = last(types.get(type));
  const fields = (records.get(type) ?? [...records.values()].join("\n")).matchAll(new RegExp(`${NAME}(?=(\\s*,\\s*${NAME})*\\s*:)`, "gu"));
  return [...new Set([...fields].map(([name]) => name))].map((name) => word(name, "name"));
}

/** how a suggestion fits at the caret: 0 it is the expected word, 1 it is possible, 2 it would be a mistake */
function fitAt(line, open) {
  const inside = open.at(-1)?.kind, started = open.some(({ kind }) => kind === "debut"), last = [...line.matchAll(TOKEN)].at(-1);
  const end = line.trimEnd().at(-1) ?? "", ended = last && last.index + last[0].length === line.trimEnd().length ? last : null;
  const word = ended?.groups.word && fold(ended[0]), keyword = word && kindOf(ended[0]) === "keyword" && !["vrai", "faux", "nulle"].includes(word);
  const isType = ({ label, kind }) => kind === "type" || TYPES.has(fold(label));
  const isValue = ({ label, kind, use }) => kind === "name" || kind === "call" && use !== "procedure" && !ACTIONS.includes(fold(label)) || ["vrai", "faux"].includes(fold(label));

  if (/(?<![\p{L}\d_])(tableau\s+de|lignes\s*[*x])\s*$/iu.test(line)) return ({ kind }) => kind === "name" ? 1 : 2; // the size comes before the type
  if (/(?<![\p{L}\d_])(tableau|matrice|fichier)\s+de(?![\p{L}\d_])/iu.test(line) || end === ":" && inside !== "selon"
    || !started && new RegExp(`^\\s*${NAME}\\s*=\\s*$`, "u").test(line)) return (item) => isType(item) ? 1 : 2;
  if (!end || end === ":" || ["alors", "faire", "sinon", "debut", "repeter"].includes(word)) return (item) => {
    const name = fold(item.label);
    if (item.kind === "name") return 1;
    if (item.kind === "call") return item.use === "fonction" || !item.use && isValue(item) && KNOWN.has(name) ? 2 : 1;
    if (isType(item)) return 2;
    if (name === (CLOSERS[inside] ?? "fin")) return open.length ? 0 : 2;
    if (name === "debut") return open.length && !started ? 0 : 2;
    if (name === "sinonsi") return inside === "si" ? 1 : 2;
    if (name === "sinon" || name === "autres") return inside === "selon" || inside === "si" && name === "sinon" ? 1 : 2;
    if (name === "retourner") return open[0]?.kind === "fonction" ? 1 : 2;
    if (BODIES.includes(name)) return started ? 2 : 1;
    return item.kind === "block" ? 1 : 2;
  };
  if (")]".includes(end) || ended && (!keyword || word.startsWith("fin"))) { // after a whole value or a whole block
    const begun = open.at(-1)?.begun || inside === "repeter"; // its closing word can be on the same line
    const next = begun ? CLOSERS[inside] : { si: "alors", pour: "faire", tantque: "faire" }[inside];
    const others = ["appartient", ...begun && inside === "si" ? ["sinon", "sinonsi"] : []];
    return ({ label }) => fold(label) === next ? 0 : others.includes(fold(label)) ? 1 : 2;
  }
  return (item) => isValue(item) ? 1 : 2;
}

/** What can be written at the caret: {start, items, chosen}, or null. `asked`: with Ctrl+Space, even before the first letter. */
export function complete(text, caret, asked = false) {
  const from = text.slice(0, caret).lastIndexOf("\n") + 1, line = plain(text.slice(from, caret));
  const tokens = [...line.matchAll(TOKEN)];
  const last = tokens.at(-1), atEnd = last && last.index + last[0].length === line.length;
  if (/[\p{L}\d_]/u.test(text[caret] ?? "") || atEnd && !last.groups.word) return null; // inside a word, a comment, a string or a number
  if (atEnd) tokens.pop();
  const start = atEnd ? last.index : line.length, field = /[\p{L}_][\p{L}\d_]*\s*\.$|\]\s*\.$/u.test(line.slice(0, start));
  if (!atEnd && !field && !asked) return null;
  if (BODIES.includes(fold(tokens.at(-1)?.[0] ?? ""))) return null; // a new name

  const find = (start) => {
    const written = line.slice(start), typed = fold(written), { open, names } = read(text, from + start, caret);
    const all = field ? fieldsIn(text, from + start - 1) : [...names, ...ITEMS], fit = field ? () => 1 : fitAt(line.slice(0, start), open);
    const exact = all.find((item) => item.label === written || fold(item.label) === typed && ITEMS.includes(item));
    const items = all.map((item) => ({ ...item, marks: match(typed, item.label), fit: fit(item) }))
      .filter((item) => item.marks && (item.label !== exact?.label || item.kind === "block"))
      .sort((a, b) => (b.label === exact?.label) - (a.label === exact?.label) || a.fit - b.fit || (a.marks.at(-1) ?? 0) - (b.marks.at(-1) ?? 0));
    // Enter after a full word such as "faux", or after "x ← " when nothing fits, must stay a new line; but "Fin" is only the start of "Fin Si" inside a Si
    const known = (exact || !field && (KNOWN.has(typed) || kindOf(written))) && !(typed === "fin" && items[0]?.fit === 0);
    return { start: from + start, items, chosen: known && exact?.kind !== "block" || items[0]?.fit === 2 && line.slice(0, start).trim() ? -1 : 0 };
  };
  // "Fin P" and "Tant q" are the start of one suggestion
  const two = line.match(/(?<![\p{L}\d_])(fin +tant|fin|sinon|tant|tableau|fichier) +[\p{L}_]+$/iu);
  const longer = two && find(two.index);
  return longer && (longer.items.length || longer.chosen < 0) ? longer : find(start);
}
