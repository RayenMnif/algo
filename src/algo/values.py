import json
from io import StringIO
from re import fullmatch, split

from algo.errors import Error
from algo.lexer import fold
from algo.nodes import BlockStatemnt


# written so that they can be used in the error messages
StringValue = "une chaîne"
NumberValue = "un nombre"
NullValue = "une valeur vide (Nulle)"
BooleanValue = "un booléen"
NativeFnvalue = "une fonction prédéfinie"
FunctionValue = "une fonction"
ProcedureValue = "une procédure"
MatriceValue = "une matrice"
TableauValue = "un tableau"
RecordValue = "un enregistrement"
FileValue = "un fichier"


class Type:
    """ a declared type; `kind` is the type of its values, None for a name that is not defined yet """
    line = None # where the program first uses it
    def __init__(self, name: str, kind: str | None, cells=None, fields=None) -> None:
        self.name = name
        self.kind = kind
        self.cells: Type | None = cells # of a tableau, a matrice or a file of values
        self.fields: dict[str, Type] | None = fields # of an enregistrement
        self.is_integer = fold(name) in ["entier", "entiers", "octet", "octets"]

    def define(self, other) -> None:
        self.kind, self.cells, self.fields = other.kind, other.cells, other.fields

    def __str__(self) -> str:
        if self.is_integer: return "un entier"
        return self.kind if fold(self.name) in VarValues else f"une valeur de type {self.name}"

    def accepts(self, value) -> bool:
        if self.is_integer and not isinstance(value.value, int): return False
        return value.type == self.kind and (self.fields is None or [*self.fields] == [*value.value])


class RunTime:
    type: str # one per class
    value = None # for the functions, which have none


def describe(value: RunTime) -> str:
    """ a value, for the error messages """
    if value.type == NumberValue: return f"le nombre {value}"
    if value.type == StringValue and len(value.value) < 30: return f'la chaîne "{value}"'
    return value.type


def count(arguments: int) -> str:
    return "aucun argument" if arguments == 0 else f"{arguments} argument{'s' if arguments > 1 else ''}"


class NumberVal(RunTime):
    type = NumberValue
    def __init__(self, value: float | int) -> None:
        self.value = value
    def __repr__(self) -> str:
        return f"{self.value}"


def to_number(text: str) -> NumberVal | None:
    if not fullmatch(r"[+-]?\d+(\.\d+)?", text): return None
    return NumberVal(float(text) if "." in text else int(text))


class NullVal(RunTime):
    type = NullValue
    def __repr__(self) -> str:
        return f"Nulle"


class BooleanVal(RunTime):
    type = BooleanValue
    def __init__(self, value: bool) -> None:
        self.value = value
    def __repr__(self) -> str:
        return "vrai" if self.value else "faux"


class NativeFnVal(RunTime):
    type = NativeFnvalue
    def __init__(self, call) -> None:
        self.call = call
    def __repr__(self) -> str:
        return f"{self.call}"


class FunctionVal(RunTime):
    type = FunctionValue
    def __init__(self, name: str, param : list[tuple[str]], body: BlockStatemnt, return_type: Type, env) -> None:
        self.name = name
        self.param = param
        self.return_type = return_type
        self.env = env
        self.body = body
    def __repr__(self) -> str:
        return f"{self.name}"


class ProcedureVal(RunTime):
    type = ProcedureValue
    def __init__(self, name: str, param : list[tuple[str]], body: BlockStatemnt, env) -> None:
        self.name = name
        self.param = param
        self.env = env
        self.body = body
    def __repr__(self) -> str:
        return f"{self.name}"


class StringVal(RunTime):
    type = StringValue
    def __init__(self, value: str) -> None:
        self.value = value
    def __repr__(self) -> str:
        return f"{self.value}"


class MatriceVal(RunTime):
    type = MatriceValue
    def __init__(self, value: list[list[RunTime]], cells: Type | None = None) -> None:
        self.value = value
        self.cells = cells
    def __repr__(self) -> str:
        return f"{self.value}"


class TableauVal(RunTime):
    type = TableauValue
    def __init__(self, value: list[RunTime], cells: Type | None = None) -> None:
        self.value = value
        self.cells = cells
    def __repr__(self) -> str:
        return f"{self.value}"


class RecordVal(RunTime):
    type = RecordValue
    def __init__(self, value: dict[str, RunTime]) -> None:
        self.value = value
    def __repr__(self) -> str:
        return f"{self.value}"


class FileVal(RunTime):
    """ a text file, or a file of values ("rb", "wb", "ab") with one JSON value per line """
    type = FileValue
    def __init__(self, cells: Type | None = None, is_text: bool = False) -> None:
        self.value = self # what the native functions receive
        self.cells = cells
        self.is_text = is_text # declared "Texte": no "b" modes
        self.name = ""
        self.mode = None # when the file is closed
    def __repr__(self) -> str:
        return f"fichier {self.name}"

    def open(self, path: str, mode: str) -> None:
        if mode not in ["r", "w", "a", "rb", "wb", "ab"]:
            Error(f"le mode '{mode}' n'existe pas : \"r\", \"w\" ou \"a\" pour un fichier texte, \"rb\", \"wb\" ou \"ab\" pour un fichier de données")
        if self.cells and "b" not in mode:
            Error(f"ce n'est pas un fichier texte, le mode doit être \"{mode}b\"")
        if self.is_text and "b" in mode:
            Error(f"ce n'est pas un fichier de données, le mode doit être \"{mode[0]}\"")
        if self.mode: self.close()
        # the folder is ignored: "D:\Bac\Notes.dat" of an exam works on any computer
        self.name = split(r"[/\\]", path)[-1]
        try:
            if "r" in mode:
                with open(self.name, encoding="utf-8-sig") as file: text = file.read()
                self.handle, self.size = StringIO(text), len(text)
            else: self.handle = open(self.name, mode[0], encoding="utf-8")
        except FileNotFoundError: Error(f"le fichier '{self.name}' n'existe pas dans le dossier courant")
        except UnicodeDecodeError: Error(f"le fichier '{self.name}' n'est pas un texte UTF-8")
        except ValueError: Error("le nom du fichier contient un caractère interdit")
        except OSError as error: Error(f"impossible d'ouvrir le fichier '{self.name}' ({error.strerror})")
        self.mode = mode

    def check_mode(self, reading: bool) -> None:
        if not self.mode: Error("le fichier n'est pas ouvert, il faut d'abord écrire Ouvrir(chemin, fichier, mode)")
        if reading != ("r" in self.mode):
            Error(f"le fichier '{self.name}' est ouvert en {'écriture' if reading else 'lecture'} (mode \"{self.mode}\")")

    def at_end(self) -> bool:
        self.check_mode(reading=True)
        return self.handle.tell() == self.size

    def read_line(self) -> str:
        if self.at_end(): Error(f"la fin du fichier '{self.name}' est atteinte, testez Fin_fichier avant de lire")
        return self.handle.readline().removesuffix("\n")

    def read(self) -> RunTime:
        """ the next value of a file of values, or the rest of a text file """
        self.check_mode(reading=True)
        if "b" not in self.mode: return StringVal(self.handle.read())
        try: value = from_json(json.loads(self.read_line()), self.cells)
        except ValueError: Error(f"'{self.name}' n'est pas un fichier de données")
        if self.cells and not self.cells.accepts(value): Error(f"'{self.name}' ne contient pas des valeurs de type {self.cells.name}")
        return value

    def write(self, values: list[RunTime], end: str) -> None:
        self.check_mode(reading=False)
        for value in values:
            if value.type == FileValue: Error("on ne peut pas écrire un fichier dans un fichier")
            if "b" not in self.mode:
                if value.type == RecordValue: Error("un fichier texte ne peut pas contenir un enregistrement, écrivez ses champs un par un")
                self.handle.write(f"{value}")
            elif self.cells and not self.cells.accepts(value):
                Error(f"le fichier '{self.name}' contient des valeurs de type {self.cells.name}, on ne peut pas y écrire {value.type}")
            else: self.handle.write(json.dumps(value, default=lambda item: item.value, ensure_ascii=False) + "\n")
        if "b" not in self.mode: self.handle.write(end)
        self.handle.flush()

    def close(self) -> None:
        if not self.mode: Error("le fichier est déjà fermé")
        self.handle.close()
        self.mode = None


def from_json(data, type: Type | None) -> RunTime:
    if isinstance(data, bool): return BooleanVal(data)
    if isinstance(data, (int, float)): return NumberVal(data)
    if isinstance(data, str): return StringVal(data)
    if isinstance(data, dict):
        fields = type and type.fields or {}
        return RecordVal({name: from_json(value, fields.get(name)) for name, value in data.items()})
    if isinstance(data, list):
        cells = type and type.cells
        if type and type.kind == MatriceValue: return MatriceVal([[from_json(cell, cells) for cell in line] for line in data], cells)
        return TableauVal([from_json(cell, cells) for cell in data], cells)
    return NullVal()


def copy_value(value: RunTime) -> RunTime:
    """ two records never share their fields """
    if value.type == RecordValue: return RecordVal({name: copy_value(field) for name, field in value.value.items()})
    if value.type == TableauValue: return TableauVal([copy_value(cell) for cell in value.value], value.cells)
    if value.type == MatriceValue: return MatriceVal([[copy_value(cell) for cell in line] for line in value.value], value.cells)
    return value


# type names, spelled as fold() returns them -> type of the value
VarValues = {"chaine": StringValue, "chaines": StringValue,
             "caractere": StringValue, "caracteres": StringValue,
             "reel": NumberValue, "reels": NumberValue,
             "entier": NumberValue, "entiers": NumberValue,
             "octet": NumberValue, "octets": NumberValue,
             "booleen": BooleanValue, "booleens": BooleanValue,
             "matrice": MatriceValue, "mat": MatriceValue,
             "tableau": TableauValue, "tab": TableauValue,
             "fichier": FileValue, "texte": FileValue,
             "nulle": NullValue}


def default_value(type: Type) -> RunTime:
    """ what a declared variable holds before its first assignment """
    if type.kind == NumberValue: return NumberVal(0 if type.is_integer else 0.0)
    if type.kind == StringValue: return StringVal("")
    if type.kind == BooleanValue: return BooleanVal(False)
    if type.kind == RecordValue: return RecordVal({name: default_value(field) for name, field in type.fields.items()})
    if type.kind == FileValue: return FileVal(type.cells, fold(type.name) == "texte")
    if type.kind == TableauValue: return TableauVal([new_cell(type.cells)], type.cells)
    if type.kind == MatriceValue: return MatriceVal([[new_cell(type.cells)]], type.cells)
    return NullVal()


def new_cell(type: Type | None) -> RunTime:
    """ a cell is empty at first, unless it has fields or cells of its own to fill, or Lire must know that it holds a string """
    filled = type and type.kind in [StringValue, RecordValue, TableauValue, MatriceValue, FileValue]
    return default_value(type) if filled else NullVal()
