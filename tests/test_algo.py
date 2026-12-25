""" run from the root of the project with: python3 -m unittest discover tests """
import base64
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def algo(code=None, stdin="", args=()):
    """ runs a script, or the interactive prompt when there is no code; ALGO_BIN tests a built executable instead of src/ """
    if "ALGO_BIN" in os.environ:
        args, env = [os.path.abspath(os.environ["ALGO_BIN"]), *args], None
    else:
        args = [sys.executable, "-m", "algo", *args]
        env = {**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": os.path.join(ROOT, "src")}
    with tempfile.TemporaryDirectory() as folder:
        if code is not None:
            path = os.path.join(folder, "test.algo")
            with open(path, "w", encoding="utf-8") as script: script.write(code)
            args.append(path)
        return subprocess.run(args, input=stdin, capture_output=True, encoding="utf-8", env=env, cwd=folder, timeout=30)


def in_procedure(body):
    return f"procedure p(T : tableau)\ndebut\n{body}\nfin\np(A)"


FACT = """fonction fact(n : entier) : entier
debut
    si n <= 1 alors retourner 1 fin_si
    retourner fact(n - 1) * n
fin
"""

SORT = """
T[0] <- 3
T[1] <- 1
T[2] <- 2
pour i de 0 a 1 faire
    pour j de 0 a 1 - i faire
        si T[j] > T[j + 1] alors
            tmp <- T[j]
            T[j] <- T[j + 1]
            T[j + 1] <- tmp
        fin_si
    fin_pour
fin_pour
ecrire(T[0], T[1], T[2])"""

# bac 2025, exercise 1: grouped parameters, and a function written after the main program
EXAM = """Algorithme Exam
T : Tableau de 9 Entier
i : Entier
Début
    Pour i de 0 à 8 Faire
        T[i] ← 40 - i * i
    Fin Pour
    Écrire(Quoi(V(T), 9, 1, 5), " ", Quoi(V(T), 10, 1, 5))
Fin

Fonction V(@T : Tab) : Tab
Début
    T[1] ← 5  T[2] ← 8  T[3] ← 9  T[4] ← 11  T[5] ← 17
    Retourner T
Fin

Fonction Quoi(T : Tab, x, a, b : Entier) : Booléen
DEBUT
    d ← a
    f ← b
    Répéter
        milieu ← (d+f) Div 2
        Si (x < T[milieu]) Alors
            f ← milieu - 1
        Sinon
            d ← milieu + 1
        FinSi
    Jusqu'à (x = T[milieu]) Ou (d > f)
    Retourner (x = T[milieu])
FIN
"""

SELON = """Procédure calcul(op : Caractère, a, b : Entier)
Début
    Selon op
        "+" : Écrire(a + b)
        "*", "x" :
            Si b = 0 Alors Écrire("nul") Sinon Écrire(a * b) Fin Si
            Écrire("fait")
        "0" .. "9" : Écrire("chiffre")
        Sinon Écrire("inconnu")
    Fin Selon
Fin
"""

RECORD = "Eleve = Enregistrement\nnom : Chaîne\nage : Entier\nFin\ne : Eleve\n"

# written like a bac exam: types, a file of records, then a text file
FILES = """Date = Enregistrement
    jour, mois : Entier
Fin
Eleve = Enregistrement
    nom : Chaîne
    ne : Date
Fin
Tab = Tableau de 30 Eleve
F_eleves = Fichier de Eleve

Algorithme Bac
F : F_eleves
R : Texte
T : Tab
e : Eleve
Début
    Ouvrir("D:\\Bac\\Eleves.dat", F, "wb")
    e.nom ← "Amine"  e.ne.jour ← 5
    Écrire(F, e)
    e.nom ← "Ines", e.ne.jour ← 9
    Écrire(F, e)
    Fermer(F)
    Ouvrir("D:\\Bac\\Eleves.dat", F, "rb")
    n ← 0
    Tant que Non Fin_fichier(F) Faire
        Lire(F, T[n])
        n ← n + 1
    Fin Tant que
    Fermer(F)
    Ouvrir("Liste.txt", R, "w")
    Pour i de n - 1 à 0 Pas -1 Faire Écrire_nl(R, T[i].nom, " ", T[i].ne.jour) Fin Pour
    Fermer(R)
    Ouvrir("Liste.txt", R, "r")
    Lire_ligne(R, ligne)
    Écrire(ligne)
    Fermer(R)
Fin
"""

# name: (program, expected output)
PROGRAMS = {
    "sinon": ('x <- 1\nsi x = 2 alors ecrire("a") sinon ecrire("b") fin_si', "b"),
    "sinon_si": ('x <- 3\nsi x = 2 alors ecrire("a") sinon_si x = 3 alors ecrire("b") sinon ecrire("c") fin_si', "b"),
    "cells are independent": (in_procedure("T[0] <- 10\nT[1] <- 20\necrire(T[0] = T[1])\nx <- T[0]\nT[0] <- T[1]\necrire(x, ' ', T[0] + 1)"), "faux\n10 21"),
    "sort": (in_procedure(SORT), "123"),
    "gap in tableau": (in_procedure("T[3] <- 5\necrire(T)"), "[Nulle, Nulle, Nulle, 5]"),
    "matrice": ("procedure p(M : matrice)\ndebut\nM[1, 2] <- 4\nM[0, 0] <- M[1, 2] * 2\necrire(M)\nfin\np(A)", "[[8], [Nulle, Nulle, 4]]"),
    "cell passed to a function": (FACT + in_procedure("T[0] <- 4\necrire(fact(T[0]))"), "24"),
    "recursion": (FACT + "ecrire(fact(5))", "120"),
    "deep recursion": ("fonction f(n : entier) : entier\ndebut\nsi n = 0 alors retourner 0 fin_si\nretourner 1 + f(n - 1)\nfin\necrire(f(500))", "500"),
    "retourner in a loop": ("fonction f() : entier\ndebut\npour i de 0 a 9 faire\nsi i = 3 alors retourner i fin_si\nfin_pour\nretourner 99\nfin\necrire(f())", "3"),
    "caller is not changed": ("procedure p(n : entier)\ndebut\nn <- n + 1\nx <- 7\nfin\nn <- 1\nx <- 2\np(50)\necrire(n, x)", "12"),
    "by reference": ("procedure permuter(@a : entier, @b : entier)\ndebut\ntmp <- a\na <- b\nb <- tmp\nfin\nx <- 1\ny <- 2\npermuter(x, y)\necrire(x, y)", "21"),
    "cells by reference": ("procedure permuter(@a : entier, @b : entier)\ndebut\ntmp <- a\na <- b\nb <- tmp\nfin\n" + in_procedure("T[0] <- 1\nT[1] <- 2\npermuter(T[0], T[1])\necrire(T)"), "[2, 1]"),
    "tableau created in a procedure": ("procedure q(T : tableau)\ndebut\nT[0] <- 1\nfin\nprocedure p()\ndebut\nq(Z)\necrire(Z[0])\nfin\np()", "1"),
    "et ou": ("a <- 4\necrire(a > 1 et a < 5)\necrire(a = 3 ou a = 4)\necrire(a = 4 ou a = 1 et a = 2)", "vrai\nvrai\nvrai"),
    "negative numbers": ("x <- -5\necrire(abs(-5), ' ', x - -2, ' ', -2 * 3)", "5 -3 -6"),
    "calls after *": ("ecrire(2 * abs(3) + 1)", "7"),
    "pour pas": ("pour i de 0 a 4 pas 2 faire ecrire(i) fin_pour", "0\n2\n4"),
    "empty pour": ("n <- 0\npour i de 0 a n - 1 faire ecrire(i) fin_pour\necrire('ok')", "ok"),
    "natives": ("ecrire(long('Hello'), ' ', pos('3456', '123456789') + 1, ' ', valeur('5'), ' ', valeur('-3.5'), ' ', estnum('-3.5'), ' ', estnum('a'))", "5 3 5 -3.5 vrai faux"),
    "natives on cells": (in_procedure("T[0] <- 'hello'\nT[1] <- -4\necrire(sous_chaine(T[0], 0, 2), effacer(T[0], 0, 2), abs(T[1]))"), "hello4"),
    "0 in names": ("x10 <- 5\necrire(x10)", "5"),
    "booleen": ("fonction f(b : booleen) : booléen\ndebut\nretourner b et 3 > 1\nfin\necrire(f(vrai))", "vrai"),
    "exam": (EXAM, "vrai faux"),
    "selon": (SELON + "calcul('+', 2, 3) calcul('x', 2, 3) calcul('7', 0, 0) calcul('-', 0, 0)", "5\n6\nfait\nchiffre\ninconnu"),
    "selon without a match": ("Selon 4\n1, 2 : Écrire('a')\n5 .. 9 : Écrire('b')\nFinSelon\nÉcrire('ok')", "ok"),
    "selon negative cases": ("Selon -2\n-1 : Écrire('a')\n-2 : Écrire('b')\nSinon : Écrire('c')\nFin Selon", "b"),
    "selon computed cases": ("a <- 2\nSelon a\n1 : Écrire('un')\na : Écrire('a')\nFin Selon", "a"),
    "selon boolean and null cases": ("Selon faux\nvrai : Écrire('v')\nfaux : Écrire('f')\nFin Selon\nSelon nulle\n1 : Écrire('un')\nnulle : Écrire('n')\nFin Selon", "f\nn"),
    "selon cases on one line": ("Selon 'b'\n'a' : Écrire(1) 'b' : Écrire(2)\nFin Selon\nSelon 7 1 .. 5 : Écrire(1) 6 .. 9 : Écrire(2) Fin Selon", "2\n2"),
    "selon list over two lines": ("Selon 4\n1 : Écrire('a')\n2, 3,\n4 : Écrire('b')\nFin Selon", "b"),
    "selon inside a si inside a selon": ("Selon 1\n1 :\nSi 1 = 1 Alors Selon 2 2 : Écrire('b') Fin Selon Fin Si\n2 : Écrire('c')\nFin Selon", "b"),
    "selon negative case after a value": ("Selon -1\n1 : x ← 3\n-1 : Écrire('neg')\nFin Selon", "neg"),
    "booleans are not numbers": ("Écrire(vrai = 1, faux = 0, vrai = vrai, 1 = 1.0)", "fauxfauxvraivrai"),
    "conditions can span lines": ("x <- 1\nSi x = 1\nEt x > 0 Alors Écrire('ok') Fin Si", "ok"),
    "slices stop at the end of the string": ("Écrire(Sous_chaine('Hello', 2, 100), Effacer('Hello', 3, 100))", "lloHel"),
    "alea with real bounds": ("Écrire(Aléa(1.9, 2.0))", "2"),
    "pour counts down": ("Pour i de 5 à 1 Pas = -2 Faire Écrire(i) FinPour\nPour i de 1 à 5 Pas -1 Faire Écrire(i) FinPour", "5\n3\n1"),
    "non": ("a ← 4\nÉcrire(Non (a = 4), Non a = 5 Et a ≥ 4)", "fauxvrai"),
    "appartient": ("Écrire(3 ∈ [1..9], 'b' ∈ {'a', 'c'}, 4 Appartient {1, 3 .. 5})", "vraifauxvrai"),
    "et stops at the first false": ("ch ← 'ab'\ni ← 2\nTant que i < Long(ch) Et ch[i] ≠ 'z' Faire i ← i + 1 Fin Tant que\nÉcrire(ch[1], i)", "b2"),
    "a boolean is a condition": ("v ← Estnum('5')\nSi v Alors Écrire('ok') Fin Si", "ok"),
    "string order": ("Écrire('abc' < 'abd', 'b' ≤ 'a')", "vraifaux"),
    "variables live after a loop": ("Pour i de 1 à 3 Faire x ← i FinPour\nÉcrire(x)", "3"),
    "fin then si on the next line": ("Procédure p()\nDébut\nÉcrire(1)\nFin\nSi 1 = 1 Alors p() FinSi", "1"),
    "declared types": ("Algorithme A\nn : Entier\nch : Chaîne de caractères\nM : Tableau de 2 lignes * 3 colonnes Entier\nDébut\nM[1, 0] ← n\nÉcrire(ch + 'x', M)\nFin", "x[[Nulle], [0]]"),
    "a variable can reuse a built-in name": ("long ← 4\nÉcrire(long)", "4"),
    "ord chr": ("Écrire(Ord('A'), Chr(66), RacineCarré(9))", "65B3.0"),
    "ecrire_nl": ("Écrire_nl(1)\nÉcrire(2)", "1\n\n2"),
    "files of records": (FILES, "Ines 9"),
    "records are copied": (RECORD + "f ← e\nf.nom ← 'x'\nÉcrire('[', e.nom, f.nom, ']')", "[x]"),
    "a record given to a procedure": ("Procédure p(a : Eleve, @b : Eleve)\nDébut\na.age ← 1\nb.age ← 2\nFin\n" + RECORD + "f : Eleve\np(e, f)\nÉcrire(e.age, f.age)", "02"),
    "@ cell found before the call": ("procedure q(@i : entier, @c : entier)\ndebut\ni <- i + 1\nc <- 9\nfin\n" + in_procedure("T[0] <- 0\nT[1] <- 1\ni <- 0\nq(i, T[i])\necrire(T)"), "[9, 1]"),
    "@ field found before the call": ("E = Enregistrement\nage : entier\nFin\nTab = Tableau de 5 E\nT : Tab\nprocedure p(@i : entier, @c : entier)\ndebut\ni <- i + 1\nc <- 9\nfin\ni <- 0\np(i, T[i].age)\necrire(T[0].age, T[1].age)", "90"),
    "pas is a whole number": ("pour i de 0 a 4 pas 4 / 2 faire ecrire(i) fin_pour", "0\n2\n4"),
    "a function is not a value": ("ecrire(long = 4)", "faux"),
    "file saved by Windows with a BOM": ("\ufeffecrire(1)", "1"),
    "ln": ("Écrire(Ln(1))", "0.0"),
    "chaine cells start as strings": ("Tab = Tableau de 5 Chaîne\nAlgorithme A\nT : Tab\nDébut\nT[2] ← T[0] + 'b'\nÉcrire(T)\nFin", "[, , b]"),
    "@ with an empty cell": ("procedure q(@a : entier, @b : reel)\ndebut\na <- a + 1\nb <- b + 1\nfin\n" + in_procedure("q(T[0], T[1])\necrire(T)"), "[1, 1.0]"),
    "pas between parentheses": ("n ← 4\nPour i de 0 à n (Pas = 2) Faire Écrire(i) Fin Pour\nPour i de Long('ab') à 0 (Pas = -2) Faire Écrire(i) Fin Pour", "0\n2\n4\n2\n0"),
    "other spellings": ("Écrire(Racine_carrée(9), 1 <> 2, 'b' dans ['a' .. 'z'])\nautres ← 5\nSelon autres\n1 : Écrire('un')\nAutres : Écrire('a')\nFin Selon", "3.0vraivrai\na"),
    "power": ("Écrire(2 ^ 3 ^ 2, ' ', 2 ** 3 * 2, ' ', -2 ^ 2, ' ', 2 ^ -1, ' ', 9 ^ 0.5, ' ', 1 ^ 10000000)", "512 16 -4 0.5 3.0 1"),
    "entier accepted as reel": ("fonction f(x : reel) : reel\ndebut\nretourner x / 2\nfin\necrire(f(valeur('5')))", "2.5"),
}

# program: the line of the mistake, part of the expected message
ERRORS = {
    'x ← 1\necrire("age: " + 5)': (2, "utilisez Convch(x)"),
    "ecrire(5 mod 0)": (1, "division par zéro"),
    "ecrire(racine_carre(-4))": (1, "positif ou nul, et non -4"),
    "ecrire(pos(1, 2))": (1, "'ch1' doit être une chaîne, et non le nombre 1"),
    "ecrire(long())": (1, "Long(ch) attend 1 argument, et non 0"),
    "ecrire(valeur('abc'))": (1, "n'est pas un nombre"),
    "pour i de 0 a 4 pas 0 faire ecrire(i) fin_pour": (1, "le pas de la boucle"),
    "fonction f(x : entire) : entier\ndebut\nretourner x\nfin": (1, "le type 'entire' n'existe pas, vouliez-vous dire 'entier' ?"),
    "procedure p(@x : entier)\ndebut\nx <- 1\nfin\np(5)": (5, "attend une variable, pas une valeur"),
    "procedure f()\ndebut\nf()\nfin\nf()": (3, "s'appelle trop de fois"),
    "retourner 5": (1, "seulement dans une fonction"),
    "x <": (1, "il manque une valeur après '<'"),
    in_procedure("T[-1] <- 1"): (3, "l'indice de 'T' doit être un entier positif"),
    "Si 3 Alors Écrire(1) FinSi": (1, "vraie ou fausse"),
    "Écrire('a' < 1)": (1, "la comparaison '<' est impossible"),
    "ch ← 'ab'\nch[0] ← 'z'": (2, "nouvelle chaîne"),
    "ch ← 'ab'\nÉcrire(ch[2])": (2, "de 0 à 1"),
    "Selon 3\n1 : Écrire(1)": (1, "il manque 'Fin Selon'"),
    "Selon 2\n1 : Écrire('a')\n2 Écrire('b')\nFin Selon": (3, "il manque ':'"),
    # the line of the block that stays open, not the end of the program
    "x ← 1\nSi x = 1 Alors\nÉcrire(x)\n\n": (2, "il manque 'Fin Si' à la fin du programme"),
    "Pour i de 1 à 3 Faire\nÉcrire(i)\nFinSi": (1, "il manque 'Fin Pour' avant 'FinSi' de la ligne 3"),
    "Si 1 = 1\nÉcrire(1)\nFinSi": (1, "il manque 'Alors'"),
    # the condition of a loop is evaluated after its body
    "x ← 1\nRépéter\nx ← x + 1\nJusqu'à y = 3": (4, "la variable 'y' n'existe pas"),
    "x ← 5\nx = 6": (2, "utilisez '←'"),
    "x := 5": (1, "utilisez '←'"),
    "x ← 1,5": (1, "un nombre à virgule s'écrit avec un point"),
    "moyenne ← 3\nÉcrire(moyene)": (2, "vouliez-vous dire 'moyenne' ?"),
    "Écrire('abc)\nx ← 1": (1, "il manque le guillemet '"),
    "x ← 5;": (1, "le symbole ';' n'existe pas"),
    "Algorithme A\nx Entier\nDébut\nFin": (2, "il manque ':'"),
    "Algorithme A\nDébut\nx : Entier\nFin": (3, "avant 'Début'"),
    "fonction f(n : entier) : entier\ndebut\nx ← n\nfin\necrire(f(1))": (5, "sans 'Retourner'"),
    "fonction f(n : entier) : entier\ndebut\nretourner 'a'\nfin\necrire(f(1))": (3, "doit retourner un entier"),
    "lire(x)": (1, "attend une saisie de plus"),
    RECORD + "e.nm ← 'a'": (6, "n'a pas de champ 'nm', vouliez-vous dire 'nom' ?"),
    RECORD + "Écrire(e)": (6, "ses champs un par un"),
    "Ouvrir('absent.txt', F, 'r')": (1, "le fichier 'absent.txt' n'existe pas"),
    "Ouvrir('a.txt', F, 'w')\nLire(F, x)": (2, "ouvert en écriture"),
    "F : Texte\nOuvrir('a.txt', F, 'wb')": (2, "pas un fichier de données"),
    "Écrire(Aléa(1.9, 1.95))": (1, "aucun entier entre"),
    "Écrire(Sous_chaine('Hello', -2, 5))": (1, "0 ≤ d ≤ f, et non d = -2"),
    "Écrire(Effacer('Hello', 4, 2))": (1, "0 ≤ d ≤ f, et non d = 4"),
    "Procédure p()\nDébut\nRetourner 3\nFin\np()": (3, "seulement dans une fonction"),
    FACT + "n <- 5\necrire(fact(N))": (FACT.count("\n") + 2, "la variable 'N' n'existe pas, vouliez-vous dire 'n' ?"),
    "x ← 3²": (1, "le symbole '²' n'existe pas"),
    "M = Tableau de 3 lignes": (1, "il manque '*'"),
    "f ← 1\nPour i de 1 à 200 Faire f ← f * i Fin Pour\nx ← f * 1.5": (3, "le résultat est trop grand"),
    "procedure p()\ndebut\necrire(1)\nfin\nx ← p()": (5, "'p' est une procédure, elle ne retourne rien"),
    "x ← Fermer(F)": (1, "la variable 'F' n'existe pas"),
    "x ← Écrire(1)": (1, "'Écrire' est une procédure, elle ne retourne rien"),
    "x ← 1.5\nPour i de 1 à 11 Faire x ← x * x Fin Pour": (2, "le résultat est trop grand"),
    "x ← 9 ^ 9 ^ 9": (1, "le résultat est trop grand"),
    "x ← 0 ^ -1": (1, "division par zéro"),
    "x ← (-8) ^ 0.5": (1, "un nombre négatif n'a pas de puissance 0.5"),
    "Ouvrir(Chr(0), F, 'w')": (1, "contient un caractère interdit"),
    "n ← 4\nPour i de 0 à n (Pas = 2 Faire Écrire(i) Fin Pour": (2, "après le pas"),
    "Écrire(Chr(55296))": (1, "aucun caractère n'a le code 55296"),
    "Pour i de 0 à 3 Pas 1.5 Faire Écrire(i) Fin Pour": (1, "doit être un entier différent de 0, et non 1.5"),
    "fonction f() : entier\ndebut\nretourner 2.5\nfin\necrire(f())": (3, "doit retourner un entier, et non le nombre 2.5"),
    in_procedure("T[200000000] ← 1"): (3, "le maximum est 1000000"),
}


class TestAlgo(unittest.TestCase):
    def test_programs(self):
        for name, (code, expected) in PROGRAMS.items():
            with self.subTest(name):
                result = algo(code)
                self.assertEqual((result.stdout.strip(), result.stderr), (expected, ""))

    def test_errors(self):
        for code, (line, message) in ERRORS.items():
            with self.subTest(code):
                result = algo(code)
                self.assertTrue(result.stderr.startswith(f"Erreur à la ligne {line} : "), result.stderr)
                self.assertIn(message, result.stderr.split("\n")[0])
                self.assertIn(f"\n    {line} | {code.split(chr(10))[line - 1].strip()}\n", result.stderr)
                self.assertEqual(result.returncode, 1)

    def test_sample(self):
        with open(os.path.join(ROOT, "examples", "tableau.algo"), encoding="utf-8") as sample:
            result = algo(sample.read(), stdin="3\n7\n8\n9\n")
        self.assertTrue(result.stdout.endswith("T[0] = 7\nT[1] = 8\nT[2] = 9\nMaximum : 9\n"), result)

    def test_site_sample(self):
        """ the program the site opens with: it can be typed on any keyboard """
        with open(os.path.join(ROOT, "examples", "moyenne.algo"), encoding="utf-8") as sample: code = sample.read()
        self.assertNotRegex(code, "[←≠≤≥∈É]|Appartient")
        result = algo(code, stdin="3\n12\n9\n15\n")
        self.assertTrue(result.stdout.endswith("Moyenne : 12.0\n"), result)

    def test_lire_variable(self):
        """ a number is stored as a number, unless the variable is declared as a string """
        code = "Algorithme A\nch : Chaîne\nDébut\nLire(ch) Lire(n)\nÉcrire('=', ch + '!', n + 1)\nFin"
        self.assertTrue(algo(code, stdin="12\n41\n").stdout.endswith("=12!42\n"))

    def test_docs(self):
        """ runs every ```algo example, and compares it with the ```text block that follows """
        for path in [os.path.join(ROOT, "README.md"), *glob.glob(os.path.join(ROOT, "docs", "*.md"))]:
            with open(path, encoding="utf-8") as page: text = page.read()
            examples = re.findall(r"```algo\n(.*?)```(?:\n\n```text\n(.*?)```)?", text, re.DOTALL)
            self.assertTrue(examples, path)
            for code, expected in examples:
                with self.subTest(path=path, code=code):
                    result = algo(code, stdin="3\n")
                    self.assertEqual(result.stderr, "")
                    if expected: self.assertEqual(result.stdout, expected)

    def test_docs_tables(self):
        """ | ... | `call` | `result` | rows """
        for path in glob.glob(os.path.join(ROOT, "docs", "*.md")):
            with open(path, encoding="utf-8") as page: rows = re.findall(r"\| `([^`|]+)` \| `([^`|]+)` \|$", page.read(), re.MULTILINE)
            for call, expected in rows:
                with self.subTest(call):
                    self.assertEqual(algo(f"ecrire({call})").stdout.strip(), expected)

    def test_docs_links(self):
        """ the site shows all the docs on one page: a title used twice would break the links to it """
        pages = {}
        for path in glob.glob(os.path.join(ROOT, "docs", "*.md")):
            with open(path, encoding="utf-8") as page: pages[os.path.basename(path)] = re.sub(r"```.*?```", "", page.read(), flags=re.DOTALL)
        titles = [title for text in pages.values() for title in re.findall(r"^#+ (.*)$", text, re.MULTILINE)]
        anchors = [re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-") for title in titles]
        self.assertEqual(len(anchors), len({*anchors}), sorted(anchors))
        for name, text in pages.items():
            for file, anchor in re.findall(r"\]\((\w+\.md)?(?:#([^)]+))?\)", text):
                with self.subTest(name, file=file, anchor=anchor):
                    self.assertIn(file or name, pages)
                    if anchor: self.assertIn(anchor, anchors)

    def test_site_files(self):
        """ the site downloads the interpreter from a list written by hand """
        with open(os.path.join(ROOT, "web", "worker.js"), encoding="utf-8") as worker:
            listed = re.findall(r'"(\w+\.py)"', re.search(r"const FILES = \[(.*?)\]", worker.read(), re.DOTALL)[1])
        files = {name for name in os.listdir(os.path.join(ROOT, "src", "algo")) if name.endswith(".py")}
        self.assertEqual({*listed}, files - {"cli.py", "__init__.py", "__main__.py"})

    def test_site_links(self):
        """ every link of the site, and every address of the sitemap, leads to a page and a section that exist """
        site, pages = "https://rayenmnif.github.io/algo/", {}
        for path in [os.path.join(ROOT, "index.html"), *glob.glob(os.path.join(ROOT, "web", "**", "*.html"), recursive=True)]:
            with open(path, encoding="utf-8") as page: pages[path] = page.read()
        with open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8") as page: pages[os.path.join(ROOT, "sitemap.xml")] = page.read()
        for path, text in pages.items():
            for link in re.findall(r'(?:href|src|content)="([^"]+)"|<loc>(.*?)</loc>', text):
                link = unquote("".join(link))
                if not link.startswith(site) and (" " in link or re.match(r"\w+:", link) or not re.search(r"[/#]|\.\w+$", link)): continue
                file, _, anchor = link.partition("#")
                target = os.path.join(ROOT, file[len(site):]) if file.startswith(site) else os.path.join(os.path.dirname(path), file) if file else path
                target = os.path.normpath(os.path.join(target, "index.html") if os.path.isdir(target) else target)
                with self.subTest(os.path.relpath(path, ROOT), link=link):
                    self.assertTrue(os.path.isfile(target), target)
                    if anchor: self.assertIn(f'id="{anchor}"', pages[target])

    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_completion(self):
        """ the words the editor suggests, for a program and a caret written | """
        with open(os.path.join(ROOT, "src", "algo", "builtins.py"), encoding="utf-8") as builtins:
            names = [name for name in re.findall(r'assignVar\("(\w{3,})"', builtins.read()) if name != "racine_carree"]
        cases = {name[:-1] + "|": name for name in names}
        cases |= {"somme <- 0\nEcrire(so|": "somme", "Tan|": "tantque", "fpo|": "finpour", "fin tant q|": "fintantque", "P = Enregistrement\n  nom, age : Entier\nFin\nx.|": "age", "x <- 3.|": None, "ecrire(1) # lon|": None, 'x <- "lon|': None, "Fonction lon|": None, "x <- |": None,
                  "N <- 5\nn <- 2\nEcrire(n|": "n"}
        # what Enter writes depends on the place of the caret
        records = "Eleve = Enregistrement\n  nom : Chaine\nFin\nPoint = Enregistrement\n  nord, y : Reel\nFin\nTab = Tableau de 9 Eleve\n"
        function = "Fonction F(note : Reel) : Reel\nDebut\n  nombre <- 1\n  Retourner nombre\nFin\n"
        first = {"Pour i de 0 a 3 Faire\n  fi|": "finpour", "Pour i de 0 a 3 Faire\n  Si i = 1 Alors\n    fi|": "finsi",
                 "Pour i de 0 a 3 Faire\n  Si i = 1 Alors\n  Fin Si\n  fin|": "finpour", "Algorithme A\nDebut\n  x <- 1\nfi|": "fin",
                 "Repeter\n  x <- 1\nj|": "jusqua", "Algorithme A\nn : Entier\nd|": "debut", "Si x > 3 a|": "alors",
                 "Tant que x > 3 f|": "faire", "faute <- 1\nSi f|": "faute", "Algorithme A\nn : e|": "entier", "x <- r|": "racine_carre",
                 records + "Algorithme A\nT : Tab\nDebut\nT[0].n|": "nom", records + "Algorithme A\nn : Entier\np : Point\nDebut\nn <- p.n|": "nord",
                 records + "Algorithme A\na : El|": "eleve", function + "Algorithme A\nDebut\nnatif <- 1\nEcrire(no|": None,
                 "nb <- 1\nna <- 2\nEcrire(n|": "na", "Procedure Poser(x : Entier)\nDebut\nFin\nAlgorithme A\nDebut\npo|": "poser",
                 "Si a = 1 Alors\nfin|": "finsi", "Si a = 1 Alors\nFin Si\nfin|": None, "x <- N|": None,
                 "Pour i de 0 a 3 Faire Ecrire(i) f|": "finpour", "Si a = 1 Alors Ecrire(a) fi|": "finsi", "Si a = 1 Alors Ecrire(a) sin|": "sinonsi",
                 "Pour i de 0 a 3 Faire Si i = 1 al|": "alors", "Repeter x <- 1 ju|": "jusqua",
                 "Si a = 1 Alors\nSinon Si a = 2 al|": "alors", "Pour i de 0 a 3 Faire Si i = 1 Alors Lire(i) Fin Si f|": "finpour",
                 "Somme <- 0\nEcrire(somme|": "somme", "N <- 5\nn <- 2\nEcrire(n|": None, "Algorithme A\nT : Tab|": None,
                 "nb <- 5\nT : Tableau de n|": "nb", "nb <- 5\nT : Tableau de nb lignes * n|": "nb", "nb <- 5\nT : Tableau de nb e|": "entier",
                 "a <- 1\nPour i de 0 à|": None, "Pour i de 0 à 3 Faire\n  x <- a|": "arrondi", 'somme <- 0\nEcrire("Somme du tableau de notes : ", so|': "somme",
                 records + 'Algorithme A\np : Point\nDebut\nEcrire("p : ", p.n|': "nord"}
        script = """
            globalThis.document = { documentElement: { dataset: {} }, getElementById: () => ({}) };
            const [url, cases] = JSON.parse(require("fs").readFileSync(0, "utf8"));
            import(url).then(({ complete }) => console.log(JSON.stringify(cases.map((text) => {
              const found = complete(text.replace("|", ""), text.indexOf("|"));
              const words = found?.items.map(({ label }) => label.normalize("NFD").toLowerCase().replace(/[^a-z0-9_]/g, ""));
              return [words, words?.[found.chosen]];
            }))));"""
        with open(os.path.join(ROOT, "web", "common.js"), "rb") as common: url = "data:text/javascript;base64," + base64.b64encode(common.read()).decode()
        result = subprocess.run(["node", "-e", script], input=json.dumps([url, [*cases, *first]]), capture_output=True, encoding="utf-8", timeout=10)
        self.assertEqual(result.stderr, "")
        for (text, expected), (words, _) in zip(cases.items(), json.loads(result.stdout)):
            with self.subTest(text):
                if expected: self.assertIn(expected, words or [])
                else: self.assertIsNone(words)
        for (text, expected), (words, chosen) in zip(first.items(), json.loads(result.stdout)[len(cases):]):
            with self.subTest(text): self.assertEqual(expected, chosen, words)

    def test_version(self):
        result = algo(args=["--version"])
        self.assertRegex(result.stdout.strip(), r"^algo \d+\.\d+\.\d+$")
        self.assertEqual((result.stderr, result.returncode), ("", 0))

    def test_missing_file(self):
        result = algo(args=["absent.algo"])
        self.assertEqual((result.stderr, result.returncode), ("Erreur : le fichier 'absent.algo' n'existe pas\n", 1))

    def test_prompt_survives_an_error(self):
        self.assertIn(">> 5\n", algo(stdin="x <- 5\nzzz\necrire(x)\n").stdout.split("n'existe pas")[1])

    def test_prompt_is_quiet_for_nothing(self):
        result = algo(stdin="ecrire(1)\nhelp\n5\nquit\n")
        self.assertNotIn("Nulle", result.stdout)
        self.assertIn("1\n>> https://github.com/RayenMnif/algo/tree/main/docs\n>> 5\n>> ", result.stdout)
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
