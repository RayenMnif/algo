// Shared by the editor (index.html) and the documentation (docs.html).
const theme = document.getElementById("theme"), root = document.documentElement;
theme.ariaPressed = root.dataset.theme === "dark";
theme.onclick = () => {
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
  theme.ariaPressed = root.dataset.theme === "dark";
  localStorage.setItem("algo-theme", root.dataset.theme);
};

// Spelled like fold() in src/algo/lexer.py: no capitals, accents or separators.
const KEYWORDS = new Set(("algorithme fonction procedure debut fin si sinon sinonsi alors finsi selon finselon tant que tantque faire "
  + "fintantque repeter jusqua pour de finpour pas retourner div mod et ou non appartient vrai faux nulle").split(" "));
const TYPES = new Set(("entier entiers reel reels chaine chaines caractere caracteres booleen booleens octet octets "
  + "tableau matrice lignes colonnes enregistrement fichier texte").split(" "));
const TOKEN = /(?<comment>#.*)|(?<word>[\p{L}_][\p{L}\d_'’]*)|(?<string>"[^"\n]*"?|'[^'\n]*'?)|(?<number>\d+(\.\d+)?)/gu;

function kindOf(word, next) {
  const folded = word.normalize("NFD").toLowerCase().replace(/[^a-z0-9]/g, "");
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
