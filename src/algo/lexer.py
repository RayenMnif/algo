from collections import deque
from difflib import get_close_matches
from functools import lru_cache
from unicodedata import normalize
from algo.errors import Error


# tokens
TT_EOF = "EOF"
# --- var types ---
TT_Entier = "Entier"
TT_Reel = "Réel"
TT_String = "Chaine"
# --- var related ---
TT_Indentifier = "Indentifier"
TT_Asignment = "Asignment"
# --- operations ---
TT_BinaryOperator = "BinaryOperator"
TT_BooleanOperator = "BooleanOperator"
TT_Non = "non"
# --- keywords ---
TT_Null = "nulle"
# --- fonctions ---
TT_Procedure = "procedure"
TT_fonction = "fonction"
TT_Retourner = "retourner"
# --- symbols ---
TT_OpenParen = "OpenParen"
TT_CloseParen = "CloseParen"
TT_OpenBrace = "OpenBrace"
TT_CloseBrace = "CLoseBrace"
TT_Comma = "Comma"
TT_Colon = "Colon"
TT_At = "At"
TT_Range = "Range"
TT_Dot = "Dot"
TT_OpenSet = "OpenSet"
TT_CloseSet = "CloseSet"
# --- keyword ---
TT_Debut = "Debut"
TT_Fin = "Fin"
TT_Algorithme = "Algorithme"
# --- if Statement ----
TT_if = "si"
TT_elif = "sinon_si"
TT_else = "sinon"
TT_alors = "alors"
TT_finsi = "fin_si"
TT_selon = "selon"
TT_finselon = "fin_selon"
# --- loops ----
TT_tantque = "tant_que"
TT_fintanque = "fin_tant_que"
TT_repeter = "repeter"
TT_jusqua = "jusqu'a"
TT_pour = "pour"
TT_pas = "pas"
TT_faire = "faire"
TT_finpour = "fin_pour"



@lru_cache(4096) # the built-in functions are looked up by this name at each call
def fold(word: str) -> str:
    """ one spelling for Répéter/repeter, FinSi/fin_si, Jusqu'à/jusqua... """
    letters = [c for c in normalize("NFD", word.lower()) if c.isalnum()]
    return "".join(letters)


def suggest(name: str, names) -> str:
    """ ", vouliez-vous dire 'x' ?" when one of the names looks like `name`, or nothing """
    known = {fold(other): other for other in names}
    close = get_close_matches(fold(name), known, n=1, cutoff=0.75)
    return f", vouliez-vous dire '{known[close[0]]}' ?" if close else ""


# spelled as fold() returns them
KEYWORDS = {"div": TT_BinaryOperator,
            "mod": TT_BinaryOperator,
            "nulle": TT_Null,
            "algorithme": TT_Algorithme,
            "fonction": TT_fonction,
            "procedure": TT_Procedure,
            "ou": TT_BooleanOperator,
            "et": TT_BooleanOperator,
            "non": TT_Non,
            "appartient": TT_BooleanOperator,
            "dans": TT_BooleanOperator,
            "si": TT_if,
            "sinonsi": TT_elif,
            "sinon": TT_else,
            "alors": TT_alors,
            "finsi": TT_finsi,
            "selon": TT_selon,
            "finselon": TT_finselon,
            "tantque": TT_tantque,
            "faire": TT_faire,
            "fintantque": TT_fintanque,
            "jusqua": TT_jusqua,
            "repeter": TT_repeter,
            "debut": TT_Debut,
            "fin": TT_Fin,
            "pour": TT_pour,
            "pas": TT_pas,
            "finpour": TT_finpour,
            "retourner": TT_Retourner}

# keywords that can be written in several words, on one line
SPACED_KEYWORDS = ["sinonsi", "finsi", "finselon", "tantque", "fintantque", "finpour"]

# the school symbols, and how the parser knows them
SYMBOLS = {"←": ("<-", TT_Asignment),
           "≠": ("!=", TT_BooleanOperator),
           "≤": ("<=", TT_BooleanOperator),
           "≥": (">=", TT_BooleanOperator),
           "∈": ("appartient", TT_BooleanOperator),
           "–": ("-", TT_BinaryOperator),
           "^": ("^", TT_BinaryOperator),
           ".": (".", TT_Dot),
           "{": ("{", TT_OpenSet),
           "}": ("}", TT_CloseSet)}


class Token:
    def __init__(self, value, type: str, text: str | None = None) -> None:
        self.value = value
        self.type = type
        self.text = text or value # as written in the program, for the error messages
        self.line = None


class Lexer:
    def __init__(self, source_code : str) -> None:
        self.src = source_code
        self.PosLine = 1

    def is_skippable(self, x: str) -> bool:
        if  x == "\n": self.PosLine += 1
        return x == " " or x == "\n" or x == "\t" or x == "\r"

    def is_word(self, x: str) -> bool:
        return x.isalpha() or x in "_'’0123456789"

    def stringify(self, src: deque[str]) -> str:
        quote = src.popleft()
        string = ""
        while src[0] != quote:
            if src[0] == "\n": Error(f"il manque le guillemet {quote} à la fin de la chaîne", self.PosLine)
            string += src.popleft()
        src.popleft()
        return string

    def tokinze(self) -> list[Token]:
        tokens : list[Token] = []
        src = deque(self.src + "\n") # the extra "\n" makes src[1] safe on the last symbol
        words = 0 # how many words end the token list, on the same line
        while src:
            if src[0] not in " \t" and not self.is_word(src[0]): words = 0

            if self.is_skippable(src[0]): src.popleft()

            elif src[0] == "#":
                src.popleft()
                while src and src[0] != "\n":
                    src.popleft()

            elif src[0] == "(":
                tokens.append(Token("(", TT_OpenParen))
                src.popleft()

            elif src[0] == ")":
                tokens.append(Token(")", TT_CloseParen))
                src.popleft()

            elif src[0] == "[":
                tokens.append(Token("[", TT_OpenBrace))
                src.popleft()

            elif src[0] == "]":
                tokens.append(Token("]", TT_CloseBrace))
                src.popleft()

            elif src[0] == ",":
                tokens.append(Token(",", TT_Comma))
                src.popleft()

            elif src[0] == "." and src[1] == ".":
                tokens.append(Token("..", TT_Range))
                src.popleft()
                src.popleft()

            elif src[0] in SYMBOLS:
                tokens.append(Token(*SYMBOLS[src[0]], src.popleft()))

            elif src[0] == ":":
                tokens.append(Token(":", TT_Colon))
                src.popleft()

            elif src[0] == "@":
                tokens.append(Token("@", TT_At))
                src.popleft()

            elif  src[0] == "<":
                if src[1] not in "-=>":
                    tokens.append(Token("<", TT_BooleanOperator))
                    src.popleft()
                elif src[1] == "=":
                    tokens.append(Token("<=", TT_BooleanOperator))
                    src.popleft()
                    src.popleft()
                elif src[1] == ">":
                    tokens.append(Token("!=", TT_BooleanOperator, "<>"))
                    src.popleft()
                    src.popleft()
                else:
                    tokens.append(Token("<-", TT_Asignment))
                    src.popleft()
                    src.popleft()

            elif src[0] == src[1] == "*":
                tokens.append(Token("^", TT_BinaryOperator, "**"))
                src.popleft()
                src.popleft()

            elif src[0] in ["+", "-", "*", "/"]:
                tokens.append(Token(src[0], TT_BinaryOperator))
                src.popleft()

            elif src[0] == ">":
                if src[1] != "=":
                    tokens.append(Token(">", TT_BooleanOperator))
                    src.popleft()
                else:
                    tokens.append(Token(">=", TT_BooleanOperator))
                    src.popleft()
                    src.popleft()

            elif src[0].isdecimal():
                is_float = False
                number = ""
                while len(src) and (src[0].isdecimal() or src[0] == "." and src[1] != "."):
                    if src[0] == ".":
                        if is_float:
                            Error(f"le nombre '{number}' est suivi d'un point de trop", self.PosLine)
                        else:
                            is_float = True
                    number += src[0]
                    src.popleft()
                tokens.append(Token(number, TT_Reel)) if is_float else tokens.append(Token(number, TT_Entier))

            elif src[0] == "=":
                tokens.append(Token("=", TT_BooleanOperator))
                src.popleft()

            elif len(src) > 2 and src[0]+src[1] == "!=":
                tokens.append(Token("!=", TT_BooleanOperator))
                src.popleft()
                src.popleft()

            elif src[0] in ["'", '"']:
                string = self.stringify(src)
                tokens.append(Token(string, TT_String, f'"{string}"'))

            elif self.is_word(src[0]):
                word =  ""
                while self.is_word(src[0]):
                    word += src.popleft()
                tokens.append(self.word_token(word))
                words += 1
                # "Fin", "Tant", "que" -> "Fin Tant que"
                while words > 1 and fold(tokens[-2].value + tokens[-1].value) in SPACED_KEYWORDS:
                    last = tokens.pop()
                    tokens[-1] = self.word_token(tokens[-1].value + last.value, f"{tokens[-1].text} {last.text}")
                    words -= 1

            else:
                hints = {";": ", passez simplement à la ligne", "%": ", le reste de la division s'écrit a Mod b", "&": ", utilisez 'Et'", "|": ", utilisez 'Ou'",
                         "!": ", utilisez 'Non' ou '≠'", **dict.fromkeys("“”„«»", ', utilisez les guillemets droits "')}
                Error(f"le symbole '{src[0]}' n'existe pas dans le langage{hints.get(src[0], '')}", self.PosLine)

            if tokens and tokens[-1].line is None: tokens[-1].line = self.PosLine

        tokens.append(Token("EOF", TT_EOF))
        tokens[-1].line = tokens[-2].line if len(tokens) > 1 else 1
        return tokens

    def word_token(self, word: str, text: str | None = None) -> Token:
        keyword = fold(word)
        return Token(keyword, KEYWORDS[keyword], text or word) if keyword in KEYWORDS else Token(word, TT_Indentifier)
