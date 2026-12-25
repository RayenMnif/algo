import sys
from math import ceil, floor, log, pi, sqrt
from random import randint
from re import findall

from algo.environment import Environment, NativeNames
from algo.errors import Error
from algo.values import *


INTEGER = "un entier"


def native(signature: str, types: list[str], call) -> NativeFnVal:
    """ checks the number and the types of the arguments, then gives their values to `call` """
    names = findall(r"\w+", signature)[1:]
    def checked(args: list[RunTime], env: Environment) -> RunTime:
        if len(args) != len(types): Error(f"{signature} attend {count(len(types))}, et non {len(args)}")
        for name, type, arg in zip(names, types, args):
            valid = isinstance(arg.value, int) and arg.type == NumberValue if type == INTEGER else arg.type == type
            if not valid: Error(f"{signature} : '{name}' doit être {type}, et non {describe(arg)}")
        return call(*[arg.value for arg in args])
    return NativeFnVal(checked)


def setup_global_env():
    sys.set_int_max_str_digits(0) # Python refuses to print more than 4300 digits
    env = Environment()
    env.variables = NativeNames()

    # --- global values ---
    # Boolean values
    env.assignVar("vrai", BooleanVal(True))
    env.assignVar("faux", BooleanVal(False))
    # global var
    env.assignVar("pi", NumberVal(pi))

    # --- input and output ---
    def write(args: list[RunTime], end: str) -> None:
        if args and args[0].type == FileValue: return args[0].write(args[1:], end)
        for arg in args:
            if arg.type == RecordValue: Error("on ne peut pas afficher un enregistrement entier, écrivez ses champs un par un")
        print(*args, end, sep="")

    env.assignVar("ecrire", NativeFnVal(lambda args, env: write(args, "")))
    # ecrire_nl: one more line break, as in the official conventions
    env.assignVar("ecrire_nl", NativeFnVal(lambda args, env: write(args, "\n")))

    # the interpreter handles lire(x) and lire(fichier, x), which change a variable
    def lire(args: list[RunTime], env: Environment) -> StringVal:
        if len(args) > 1 or args and args[0].type != StringValue: Error("Lire attend une variable : Lire(n), Lire(T[0]) ou Lire(fichier, x)")
        try: return StringVal(input(args[0].value if args else "> "))
        except EOFError: Error("le programme attend une saisie de plus : ajoutez une ligne aux entrées")

    env.assignVar("lire", NativeFnVal(lire))
    env.assignVar("lire_ligne", NativeFnVal(lambda args, env: Error("Lire_ligne attend un fichier et une variable : Lire_ligne(fichier, ligne)")))

    # --- files ---
    def ouvrir(args: list[RunTime], env: Environment) -> None:
        # the path comes first in the official conventions, some exams write the file first
        files = [arg for arg in args if arg.type == FileValue]
        texts = [arg.value for arg in args if arg.type == StringValue]
        if (len(args), len(files), len(texts)) != (3, 1, 2): Error('Ouvrir attend un chemin, un fichier et un mode : Ouvrir("Notes.txt", F, "r")')
        files[0].open(*texts)

    env.assignVar("ouvrir", NativeFnVal(ouvrir))
    env.assignVar("fermer", native("Fermer(fichier)", [FileValue], lambda file: file.close()))
    env.assignVar("fin_fichier", native("Fin_fichier(fichier)", [FileValue], lambda file: BooleanVal(file.at_end())))

    # --- numbers ---
    def racine_carre(x):
        if x < 0: Error(f"Racine_carré(x) : 'x' doit être positif ou nul, et non {x}")
        return NumberVal(sqrt(x))

    def ln(x):
        if x <= 0: Error(f"Ln(x) : 'x' doit être strictement positif, et non {x}")
        return NumberVal(log(x))

    def alea(a, b):
        low, high = ceil(a), floor(b)
        if low > high: Error(f"Aléa(a, b) : aucun entier entre {a} et {b}")
        return NumberVal(randint(low, high))

    env.assignVar("arrondi", native("Arrondi(x)", [NumberValue], lambda x: NumberVal(round(x))))
    env.assignVar("racine_carre", native("Racine_carré(x)", [NumberValue], racine_carre))
    env.assignVar("racine_carree", env.variables["racine_carre"]) # a common spelling
    env.assignVar("ln", native("Ln(x)", [NumberValue], ln))
    env.assignVar("ent", native("Ent(x)", [NumberValue], lambda x: NumberVal(int(x))))
    env.assignVar("abs", native("Abs(x)", [NumberValue], lambda x: NumberVal(abs(x))))
    env.assignVar("alea", native("Aléa(a, b)", [NumberValue, NumberValue], alea))

    # --- strings ---
    env.assignVar("long", native("Long(ch)", [StringValue], lambda ch: NumberVal(len(ch))))
    env.assignVar("pos", native("Pos(ch1, ch2)", [StringValue, StringValue], lambda ch1, ch2: NumberVal(ch2.find(ch1))))
    env.assignVar("majus", native("Majus(ch)", [StringValue], lambda ch: StringVal(ch.upper())))
    def check_slice(name, d, f):
        if not 0 <= d <= f: Error(f"{name}(ch, d, f) : il faut 0 ≤ d ≤ f, et non d = {d}, f = {f}")

    def sous_chaine(ch, d, f):
        check_slice("Sous_chaîne", d, f)
        return StringVal(ch[d:f])

    def effacer(ch, d, f):
        check_slice("Effacer", d, f)
        return StringVal(ch[:d] + ch[f:])

    env.assignVar("sous_chaine", native("Sous_chaîne(ch, d, f)", [StringValue, INTEGER, INTEGER], sous_chaine))
    env.assignVar("effacer", native("Effacer(ch, d, f)", [StringValue, INTEGER, INTEGER], effacer))

    # --- conversions ---
    def valeur(ch):
        return to_number(ch) or Error(f'Valeur(ch) : la chaîne "{ch}" n\'est pas un nombre, vérifiez-la avant avec Estnum(ch)')

    def to_ord(c):
        if len(c) != 1: Error(f'Ord(c) : \'c\' doit être un seul caractère, et non la chaîne "{c}"')
        return NumberVal(ord(c))

    def to_chr(d):
        # 0xD800 to 0xDFFF are reserved codes, not characters: Python cannot print them
        if not 0 <= d <= 0x10FFFF or 0xD800 <= d <= 0xDFFF: Error(f"Chr(d) : aucun caractère n'a le code {d}")
        return StringVal(chr(d))

    valeur_of_string = native("Valeur(ch)", [StringValue], valeur)
    # lire(x) already converted a number
    env.assignVar("valeur", NativeFnVal(lambda args, env: args[0] if len(args) == 1 and args[0].type == NumberValue else valeur_of_string.call(args, env)))
    env.assignVar("estnum", native("Estnum(ch)", [StringValue], lambda ch: BooleanVal(to_number(ch) is not None)))
    env.assignVar("convch", native("Convch(x)", [NumberValue], lambda x: StringVal(str(x))))
    env.assignVar("ord", native("Ord(c)", [StringValue], to_ord))
    env.assignVar("chr", native("Chr(d)", [INTEGER], to_chr))

    return Environment(env, is_function=True) # a program can reuse a built-in name for a variable
