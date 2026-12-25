<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo-dark.svg">
    <img src="docs/images/logo-light.svg" alt="Algo" width="260">
  </picture>
</h1>

<p align="center">Run the pseudo-code ("algorithmique") taught in Tunisian high schools.</p>

<p align="center">
  <a href="https://rayenmnif.github.io/algo/web/"><b>Try it in your browser</b></a> ·
  <a href="https://rayenmnif.github.io/algo/web/docs.html">Documentation (in French)</a> ·
  <a href="https://github.com/RayenMnif/algo/issues">Report a problem</a>
</p>

<p align="center">
  <a href="https://github.com/RayenMnif/algo/actions/workflows/tests.yml"><img src="https://github.com/RayenMnif/algo/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
</p>

<p>
  <a href="https://rayenmnif.github.io/algo/web/">
    <img src="docs/images/editor-dark.png" alt="The Algo web page: a program on the left, its inputs and its result on the right">
  </a>
</p>

Students write this language on paper, where nothing tells them whether a program works.
Algo lets them run it, see the result and find their mistakes.

**Élève ?** [Essayez Algo en ligne](https://rayenmnif.github.io/algo/web/), sans rien installer, ou lisez la
[documentation en français](https://rayenmnif.github.io/algo/web/docs.html). Pour réviser, il y a aussi
[vingt exercices du bac corrigés](https://rayenmnif.github.io/algo/web/exercices/) et les
[algorithmes classiques](https://rayenmnif.github.io/algo/web/algorithmes/) : tris, recherche dichotomique, PGCD…

> [!NOTE]
> Algo is in beta. The language can still change, and some of the school syntax is
> [not supported yet](docs/langage.md#limites-connues).

## What it looks like

A program is written as it is in class:

```algo
Fonction fact(n : Entier) : Entier
Début
    Si n ≤ 1 Alors
        Retourner 1
    Fin Si
    Retourner n * fact(n - 1)
Fin

Écrire("5! = ", fact(5))
```

```text
5! = 120
```

When something is wrong, Algo gives the line, the problem and, if it can, the fix. Here, `moyenne` is misspelled:

```text
Erreur à la ligne 2 : la variable 'moyene' n'existe pas, vouliez-vous dire 'moyenne' ?

    2 | Écrire(moyene)
```

Symbols that are not on the keyboard have [another spelling](docs/langage.md#le-langage): `<-` for `←`, `<=` for `≤`.

## What it supports

| Topic | In the language |
|---|---|
| [Conditions](docs/langage.md#conditions) | `Si`, `Sinon Si`, `Selon` |
| [Loops](docs/langage.md#boucles) | `Pour`, `Tant que`, `Répéter` |
| [Functions and procedures](docs/langage.md#fonctions-et-procédures) | recursion, passing by value or by address (`@`) |
| [Arrays and matrices](docs/langage.md#tableaux-et-matrices) | `T[i]`, `M[i, j]` |
| [Records](docs/langage.md#nouveaux-types-et-enregistrements) | `Enregistrement`, new types |
| [Files](docs/langage.md#fichiers) | text files and data files |
| [Built-in functions](docs/fonctions.md) | `Écrire`, `Lire`, `Long`, `Aléa`… |

## Install

The [web version](https://rayenmnif.github.io/algo/web/) needs no installation. To run Algo on your computer, download a
standalone executable from the [latest release](https://github.com/RayenMnif/algo/releases/latest). Python is not
required.

| Platform | Download | Run |
|---|---|---|
| Windows x64 | `algo-<version>-windows-x64.zip` | unzip, then `algo.exe` |
| Linux x86_64 | `algo-<version>-linux-x86_64.tar.gz` | `tar xzf algo-<version>-linux-x86_64.tar.gz`, then `./algo` |
| macOS Apple Silicon | `algo-<version>-macos-arm64.tar.gz` | `tar xzf algo-<version>-macos-arm64.tar.gz`, then `./algo` |
| macOS Intel | `algo-<version>-macos-x86_64.tar.gz` | `tar xzf algo-<version>-macos-x86_64.tar.gz`, then `./algo` |

Each release also attaches `SHA256SUMS.txt`. On Windows, if SmartScreen blocks `algo.exe`, click "More info", then "Run
anyway". On macOS, if Gatekeeper blocks the downloaded binary, run `xattr -d com.apple.quarantine ./algo`.

You can also install Algo with Python 3.11 or newer and pip:

```
pip install git+https://github.com/RayenMnif/algo
```

```
algo program.algo   # run a file
algo                # interactive prompt
algo --version      # print the version
```

> [!WARNING]
> Do not use `pip install algo`: that name belongs to an unrelated package on PyPI.

### Releases

Pushing a version tag such as `v1.0.0` runs the Release workflow, which builds the four standalone executables on
native Windows, Linux and macOS runners, tests each one, and publishes them with their SHA256 checksums on the GitHub
Release. The version in `src/algo/__init__.py` must match the tag (`1.0.0` for `v1.0.0`). The workflow can also be run
manually from the Actions tab to build and test the executables without publishing a release.

## Contributing

Bug reports, missing school syntax and corrections to the docs are all welcome. For a bug, open an
[issue](https://github.com/RayenMnif/algo/issues) with the program, what you expected and what you got.

```
git clone https://github.com/RayenMnif/algo
cd algo
pip install -e .
python3 -m unittest discover tests
```

The tests also run every example in this README and in `docs/`. A change to the language needs a
program in `tests/test_algo.py` and an update of `docs/`.

### Where things are

| Path | Content |
|---|---|
| `src/algo/lexer.py` | cuts the text into tokens |
| `src/algo/parser.py`, `nodes.py` | turns the tokens into a syntax tree |
| `src/algo/interpreter.py` | runs the tree |
| `src/algo/environment.py`, `values.py` | variables and the values they hold |
| `src/algo/builtins.py` | built-in functions (`ecrire`, `lire`, `long`…) |
| `src/algo/cli.py` | the `algo` command |
| `web/` | the website: the editor, and the pages made from `docs/` |
| `docs/` | student documentation, classic algorithms and corrected exam exercises, in French |
| `examples/` | sample programs |

A new file in `src/algo/` must also be added to the list in `web/worker.js`, and a new built-in function to the words the
editor suggests, in `web/common.js`.

### The website

`web/index.html` runs Algo in the browser, with no server: [Pyodide](https://pyodide.org) runs the same Python code as the
command line. The share button makes a link that holds the program itself, so nothing is stored anywhere.

The other pages (`web/docs.html`, `web/algorithmes/`, `web/exercices/`) and `sitemap.xml` are written from the Markdown files of
`docs/`, so that search engines can read them. After a change in `docs/`, run this and commit the result (it needs
[Node.js](https://nodejs.org) and a connection, and the tests on GitHub fail if you forget):

```
node web/build.mjs
```

To work on the website, run this from the root of the repository and open <http://localhost:8000/web/>:

```
python3 -m http.server
```

## History

I built Algo in 2024, when I was in 3ème année Sciences de l'informatique,
and renewed it in 2026. The school conventions may have changed since then, so parts of it can be
outdated. If something does not match what you learn in class, please open an
[issue](https://github.com/RayenMnif/algo/issues).

## License

[MIT](LICENSE). Created by Rayen Mnif.
