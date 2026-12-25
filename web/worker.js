// Runs the interpreter away from the page, so the Stop button can end an infinite loop.
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

// The command line (cli.py) is not needed here. __init__.py only holds the version.
const FILES = [
  "builtins.py", "environment.py", "errors.py", "interpreter.py", "lexer.py", "nodes.py", "parser.py", "values.py",
];

const RUNNER = `
import io, sys
sys.path.insert(0, "/src")
sys.setrecursionlimit(3000) # lower than the command line: 5000 overflows the browser stack
from algo.builtins import setup_global_env
from algo.errors import AlgoError
from algo.interpreter import evaluate
from algo.parser import Parser

MAX_SORTIE = 100_000 # characters: the page freezes if an endless ecrire() keeps sending

class SortieTropLongue(Exception): pass

class Sortie:
    def __init__(self): self.ligne, self.taille = "", 0
    def write(self, texte):
        self.ligne += texte
        self.taille += len(texte)
        if "\\n" in texte: self.flush() # one message per line
        if self.taille > MAX_SORTIE: raise SortieTropLongue
    def flush(self):
        envoyer(self.ligne)
        self.ligne = ""

class Entrees(io.StringIO):
    def readline(self, *args):
        ligne = super().readline(*args)
        sys.stdout.write(ligne) # shows what lire() received, like a terminal
        return ligne

def executer(code, entrees):
    """ returns the error that ended the program, if any """
    sys.stdout = Sortie()
    sys.stdin = Entrees(entrees + "\\n" if entrees else "")
    try: evaluate(Parser(code).produce_ast(), setup_global_env())
    except AlgoError as erreur: return erreur.report(code)
    except RecursionError: return "Le programme est trop imbriqué."
    except SortieTropLongue: return "Programme arrêté : le résultat est trop long."
    finally: sys.stdout.flush()
`;

async function download(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(`${url} : ${response.status}`);
  return response.arrayBuffer();
}

async function start() {
  const [pyodide, , ...sources] = await Promise.all([
    loadPyodide(),
    // loadPyodide() waits forever when this file fails, so it is also fetched here to see the failure.
    download("https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.asm.wasm"),
    ...FILES.map((file) => download(new URL(`../src/algo/${file}`, import.meta.url), { cache: "no-cache" })), // never old and new files together
  ]);
  pyodide.FS.mkdirTree("/src/algo");
  FILES.forEach((file, i) => pyodide.FS.writeFile(`/src/algo/${file}`, new Uint8Array(sources[i])));
  pyodide.globals.set("envoyer", (text) => { postMessage({ type: "output", text }); });
  pyodide.runPython(RUNNER);
  return pyodide.globals.get("executer");
}

const ready = start();
ready.then(
  () => postMessage({ type: "ready" }),
  (error) => {
    console.error(error);
    postMessage({ type: "failed" });
  },
);

onmessage = async ({ data }) => {
  const run = await ready;
  try {
    postMessage({ type: "done", error: run(data.code, data.inputs) });
  } catch (error) {
    // the last line of a Python traceback is the error itself
    postMessage({ type: "crashed", text: error.message.trim().split("\n").pop() });
  }
};
