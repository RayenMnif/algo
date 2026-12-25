import operator
from math import isfinite

from algo.environment import Environment
from algo.errors import AlgoError, Error
from algo.lexer import fold, suggest
from algo.nodes import *
from algo.values import *


class ReturnException(Exception):
    """ carries the value of 'retourner' up to the function call """
    def __init__(self, value: RunTime, line: int | None) -> None:
        self.value = value
        self.line = line


COMPARISONS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge,
               "=": operator.eq, "!=": operator.ne}
OPERATIONS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv, "mod": operator.mod, "div": operator.floordiv}

MAX_INDEX = 1_000_000 # a tableau grows up to the index, a huge one would fill the memory
MAX_BITS = 1_000_000 # of a ^ b, about 300 000 digits: Python would compute 9 ^ 9 ^ 9 for hours


def is_true(condition: Expression, env: Environment) -> bool:
    value = evaluate(condition, env)
    if value.type != BooleanValue: Error(f"une condition doit être vraie ou fausse, et non {describe(value)}")
    return value.value


def eval_if_statement(ifStmnt: ifStatement, env: Environment) -> RunTime:
    for condition, statement in ifStmnt.cases:
        if is_true(condition, env):
            return statement.run(env)
    if ifStmnt.else_case:
        return ifStmnt.else_case.run(env)
    return NullVal()


def eval_boolean_operation(bo: BooleanOperation, env: Environment) -> RunTime:
    # the right side is not evaluated when the left side is enough: i < long(ch) et ch[i] = "a"
    if bo.op == "et": return BooleanVal(is_true(bo.LeftOp, env) and is_true(bo.RightOp, env))
    if bo.op == "ou": return BooleanVal(is_true(bo.LeftOp, env) or is_true(bo.RightOp, env))
    return BooleanVal(compare(bo.LeftOp.run(env), bo.RightOp.run(env), bo.op))


def compare(left: RunTime, right: RunTime, op: str) -> bool:
    if left.type == right.type and left.type in (NumberValue, StringValue): return COMPARISONS[op](left.value, right.value)
    for value in [left, right]:
        if value.type in [MatriceValue, TableauValue]: Error(f"on ne peut pas comparer {value.type} entier, il faut choisir une case : T[i] ou M[i, j]")
        if value.type == RecordValue: Error("on ne peut pas comparer un enregistrement entier, il faut choisir un champ : e.nom")
    if left.type != right.type:
        if op in ["=", "!="]: return op == "!=" # vrai = 1 is false, Python would say true
        impossible("la comparaison", op, left, right)
    if op not in ["=", "!="]:
        impossible("la comparaison", op, left, right)
    return COMPARISONS[op](left.value, right.value)


def impossible(what: str, op: str, left: RunTime, right: RunTime) -> None:
    types = {left.type, right.type}
    hint = ""
    if NullValue in types: hint = " : une variable ou une case n'a pas encore reçu de valeur"
    elif op == "+" and types == {StringValue, NumberValue}: hint = " : utilisez Convch(x) pour transformer le nombre en chaîne"
    elif types == {StringValue, NumberValue}: hint = " : utilisez Valeur(ch) pour transformer la chaîne en nombre"
    Error(f"{what} '{op}' est impossible entre {left.type} et {right.type}{hint}")


def is_among(value: RunTime, choices: list[tuple[Expression, Expression]], env: Environment) -> bool:
    for first, last in choices:
        low = first.run(env)
        if first is last:
            if compare(value, low, "="): return True
        elif compare(value, low, ">=") and compare(value, last.run(env), "<="): return True
    return False


def eval_selon(selon: Selon, env: Environment) -> RunTime:
    value = selon.selector.run(env)
    for choices, statement in selon.cases:
        if is_among(value, choices, env): return statement.run(env)
    return selon.else_case.run(env) if selon.else_case else NullVal()


def eval_binary_operation(binop: BinaryOperation, env: Environment) -> RunTime:
    left = binop.LeftOp.run(env)
    right = binop.RightOp.run(env)
    if left.type == NumberValue and right.type == NumberValue:
        return eval_numeric_binary_expression(left, right, binop.op)
    if left.type == StringValue and right.type == StringValue:
        if binop.op == "+": return StringVal(left.value + right.value)
        Error(f"l'opération '{binop.op}' est impossible entre deux chaînes, seul '+' peut les assembler")
    impossible("l'opération", binop.op, left, right)


def eval_numeric_binary_expression(LeftOp: NumberVal, RightOp: NumberVal, op) -> NumberVal:
    left = LeftOp.value
    right = RightOp.value
    if right == 0 and op in ["/", "mod", "div"]:
        Error(f"division par zéro : la valeur à droite de '{op}' est 0")
    result = power(left, right) if op == "^" else OPERATIONS[op](left, right)
    if isinstance(result, float) and not isfinite(result): Error("le résultat est trop grand")
    return NumberVal(result)

def power(base: int | float, exponent: int | float) -> int | float:
    if base == 0 and exponent < 0: Error(f"division par zéro : 0 ^ {exponent} n'existe pas")
    if base < 0 and exponent % 1 != 0: Error(f"un nombre négatif n'a pas de puissance {exponent}, l'exposant doit être un entier")
    if isinstance(base, int) and isinstance(exponent, int) and abs(base) > 1 and base.bit_length() * exponent > MAX_BITS: Error("le résultat est trop grand")
    return base ** exponent

def eval_program(program : Program, env: Environment) -> RunTime:
    last_evaluated = NullVal()
    # functions first: the main program can be written above them
    body = sorted(program.body, key=lambda statement: statement.type not in [NodeFunction, NodeProcedure])
    try:
        for statement in body:
            last_evaluated =  evaluate(statement, env)
    except ReturnException as returned: Error("'Retourner' s'utilise seulement dans une fonction", returned.line)
    except RecursionError: Error("les calculs sont trop imbriqués")
    return last_evaluated

def eval_Var(var: Indentifier, env: Environment) -> RunTime:
    return env.lookUpVar(var.name)

def eval_assignment(assig: Assignment, env: Environment):
    return assign_to(assig.var, assig.value.run(env), env)

def assign_to(target: Expression, value: RunTime, env: Environment) -> RunTime:
    """ stores value in a variable, in one cell of a tableau/matrice or in one field """
    if value.type == RecordValue: value = copy_value(value)
    if target.type == NodeIndentifier:
        return env.assignVar(target.name, value)
    place, key = locate(target, env)
    place[key] = value
    return value

def locate(target: Expression, env: Environment) -> tuple[list | dict, int | str]:
    """ where a cell or a field is stored: the value is place[key] """
    if target.type == NodeField: return locate_field(target, env), target.name
    ds = eval_container(target.callee, env)
    if ds.type == StringValue:
        Error(f"on ne peut pas changer un caractère de la chaîne '{label(target.callee)}', il faut construire une nouvelle chaîne")
    return locate_cell(target, ds, env)

def eval_block_statement(block: BlockStatemnt, env: Environment) -> RunTime:
    last_evaluated = NullVal()
    for statement in block.body:
        last_evaluated = evaluate(statement, env)
    return last_evaluated

def eval_loop_tantque_repeter(loop: loopTantqueRepeter, env: Environment) -> RunTime:
    if not loop.tant_que:
        loop.stmnt.run(env)
        while not is_true(loop.condition, env):
            loop.stmnt.run(env)
    else:
        while is_true(loop.condition, env):
            loop.stmnt.run(env)
    return NullVal()

def eval_for_loop(loop: forLoop, env: Environment) -> RunTime:
    interval = [num.run(env) for num in loop.interval]
    if any(num.type != NumberValue for num in interval): Error("les bornes et le pas de la boucle 'Pour' doivent être des nombres")
    i = interval[0].value
    pas = interval[2].value if len(interval) == 3 else 1
    if pas == 0 or pas % 1 != 0: Error(f"le pas de la boucle 'Pour' doit être un entier différent de 0, et non {pas}")
    pas = int(pas) # 4 / 2 is 2.0
    while i <= interval[1].value if pas > 0 else i >= interval[1].value:
        env.assignVar(loop.var_name, NumberVal(i))
        loop.stmnt.run(env)
        i += pas
    return NullVal()

def read_into(target: Expression, typed: StringVal, env: Environment) -> RunTime:
    """ lire(x): stores a number when the text is one, unless x already holds a string """
    exists = target.type != NodeIndentifier or env.available(target.name)
    is_string = exists and evaluate(target, env).type == StringValue
    return assign_to(target, typed if is_string else to_number(typed.value) or typed, env)

def eval_native_call(function: CallExpresstion, caller: NativeFnVal, env: Environment) -> RunTime:
    name, args = fold(function.callee.name), function.args
    if name == "lire" and len(args) == 1 and args[0].type in TARGETS:
        return read_into(args[0], caller.call([], env), env)
    if name in ["lire", "lireligne"] and len(args) == 2:
        file = evaluate(args[0], env)
        if file.type != FileValue: Error(f"pour lire au clavier, {function.callee.name} prend une seule variable ; pour un fichier, écrivez {function.callee.name}(fichier, variable)")
        if args[1].type not in TARGETS: Error(f"{function.callee.name} doit mettre la valeur lue dans une variable")
        return assign_to(args[1], file.read() if name == "lire" else StringVal(file.read_line()), env)
    if name == "lireligne": return caller.call([], env) # shows how to use it
    if name == "ouvrir": # the file variable may not be declared
        for arg in args:
            if arg.type == NodeIndentifier and not env.available(arg.name): env.assignVar(arg.name, FileVal())
    result = caller.call([arg.run(env) for arg in args], env)
    if result is None and not function.alone: no_result(function)
    return result or NullVal()

def no_result(function: CallExpresstion) -> None:
    Error(f"'{function.callee.name}' est une procédure, elle ne retourne rien : écrivez-la seule sur sa ligne")

def eval_call_expression(function: CallExpresstion, env: Environment) -> RunTime:
    name = function.callee.name
    caller = env.lookUpVar(name, "la fonction ou procédure", "")
    if caller.type == NativeFnvalue: return eval_native_call(function, caller, env)
    if caller.type not in [FunctionValue, ProcedureValue]: Error(f"'{name}' est {caller.type}, pas une fonction ou une procédure")
    if caller.type == ProcedureValue and not function.alone: no_result(function)

    func_env = Environment(caller.env, is_function=True)
    if len(caller.param) != len(function.args):
        Error(f"{name}({', '.join(param for param, _, _ in caller.param)}) attend {count(len(caller.param))}, et non {len(function.args)}")

    places = {} # found before the call, which can change i in p(i, T[i])
    for (param, type, by_reference), arg in zip(caller.param, function.args):
        # an unknown variable is created when the call can fill it, otherwise it is a mistake
        fillable = by_reference or type.kind in [TableauValue, MatriceValue]
        if fillable and arg.type == NodeIndentifier and not env.available(arg.name): env.assignVar(arg.name, default_value(type))
        if by_reference and arg.type not in TARGETS: Error(f"{name} : le paramètre '@{param}' attend une variable, pas une valeur")
        if by_reference and arg.type != NodeIndentifier:
            place, key = places[param] = locate(arg, env)
            value = default_value(type) if place[key].type == NullValue else place[key] # p can fill an empty cell
        else: value = arg.run(env)
        if not type.accepts(value): Error(f"{name} : le paramètre '{param}' doit être {type}, et non {describe(value)}")
        func_env.variables[param] = copy_value(value) if value.type == RecordValue else value

    func_return, line = NullVal(), None
    try: caller.body.run(func_env)
    except ReturnException as returned:
        if caller.type == ProcedureValue: Error("'Retourner' s'utilise seulement dans une fonction", returned.line)
        func_return, line = returned.value, returned.line
    except RecursionError: Error(f"'{name}' s'appelle trop de fois : vérifiez la condition qui arrête la récursivité (le site s'arrête après 150 à 500 appels imbriqués, un ordinateur après 500 à 1600)")
    # '@' parameters: copy the final value back to the caller
    for (param, _, by_reference), arg in zip(caller.param, function.args):
        if param in places:
            place, key = places[param]
            place[key] = func_env.variables[param]
        elif by_reference: assign_to(arg, func_env.variables[param], env)
    if caller.type == ProcedureValue: return NullVal()
    if not caller.return_type.accepts(func_return):
        if line is None: Error(f"la fonction '{name}' s'est terminée sans 'Retourner'")
        Error(f"la fonction '{name}' doit retourner {caller.return_type}, et non {describe(func_return)}", line)
    return func_return

def eval_fonction(function: Function, env: Environment) -> RunTime:
    return env.assignVar(function.callee.name, FunctionVal(function.callee.name, function.parameters, function.statement, function.return_type, env))
    
def eval_procedure(function: Function, env: Environment) -> RunTime:
    return env.assignVar(function.callee.name, ProcedureVal(function.callee.name, function.parameters, function.statement, env))

def eval_declaration(declaration: Declaration, env: Environment) -> RunTime:
    for name, type, _ in declaration.variables:
        env.variables[name] = default_value(type)
    return NullVal()

def eval_container(node: Expression, env: Environment) -> RunTime:
    """ the tableau or the record that holds a cell or a field """
    if node.type != NodeIndentifier: return node.run(env)
    return env.lookUpVar(node.name, advice=", il faut la déclarer avec son type avant 'Début'")

def eval_ds_call(call: DsCall, env: Environment) -> RunTime:
    ds = eval_container(call.callee, env)
    if ds.type == StringValue:
        index = call.args[0].run(env).value
        if len(call.args) != 1: Error(f"'{label(call.callee)}' est une chaîne, il faut un seul indice : {label(call.callee)}[i]")
        if type(index) is not int or not 0 <= index < len(ds.value):
            name = label(call.callee)
            Error(f"l'indice {index} est en dehors de la chaîne '{name}'" + (f", ses indices vont de 0 à {len(ds.value) - 1}" if ds.value else " qui est vide"))
        return StringVal(ds.value[index])
    cells, i = locate_cell(call, ds, env)
    return cells[i]

def locate_cell(call: DsCall, ds: RunTime, env: Environment) -> tuple[list[RunTime], int]:
    """ returns the list holding the cell and the index in it, missing cells are created """
    name = call.callee # its label() is only needed for an error
    if ds.type not in [MatriceValue, TableauValue]: Error(f"'{label(name)}' est {ds.type}, pas un tableau")
    if ds.type == MatriceValue and len(call.args) != 2: Error(f"'{label(name)}' est une matrice, il faut deux indices : {label(name)}[ligne, colonne]")
    if ds.type == TableauValue and len(call.args) != 1: Error(f"'{label(name)}' est un tableau, il faut un seul indice : {label(name)}[i]")
    indexes = [arg.run(env) for arg in call.args]
    for index in indexes:
        if type(index.value) is not int or index.value < 0:
            Error(f"l'indice de '{label(name)}' doit être un entier positif ou nul, et non {describe(index)}")
        if index.value > MAX_INDEX: Error(f"l'indice {index} de '{label(name)}' est trop grand, le maximum est {MAX_INDEX}")
    cells = ds.value
    if ds.type == MatriceValue:
        while len(cells) <= indexes[0].value: cells.append([new_cell(ds.cells)])
        cells = cells[indexes[0].value]
    while len(cells) <= indexes[-1].value: cells.append(new_cell(ds.cells))
    return cells, indexes[-1].value

def locate_field(field: Field, env: Environment) -> dict[str, RunTime]:
    """ returns the fields of the record """
    record, name = eval_container(field.record, env), label(field.record)
    if record.type != RecordValue: Error(f"'{name}' est {record.type}, pas un enregistrement")
    if field.name not in record.value:
        Error(f"'{name}' n'a pas de champ '{field.name}'" + (suggest(field.name, record.value) or f", ses champs sont : {', '.join(record.value)}"))
    return record.value


def eval_return(statement: ReturnStatement, env: Environment) -> RunTime:
    raise ReturnException(statement.value.run(env), statement.line)


EVALUATORS = {
    Program: eval_program,
    BlockStatemnt: eval_block_statement,
    Declaration: eval_declaration,
    Function: eval_fonction,
    Procedure: eval_procedure,
    ReturnStatement: eval_return,
    Assignment: eval_assignment,
    ifStatement: eval_if_statement,
    Selon: eval_selon,
    loopTantqueRepeter: eval_loop_tantque_repeter,
    forLoop: eval_for_loop,
    BinaryOperation: eval_binary_operation,
    BooleanOperation: eval_boolean_operation,
    CallExpresstion: eval_call_expression,
    Indentifier: eval_Var,
    DsCall: eval_ds_call,
    Field: lambda node, env: locate_field(node, env)[node.name],
    Not: lambda node, env: BooleanVal(not is_true(node.value, env)),
    Belongs: lambda node, env: BooleanVal(is_among(node.value.run(env), node.choices, env)),
    Reel: lambda node, env: node.value,
    Entier: lambda node, env: node.value,
    String: lambda node, env: node.value,
    Null: lambda node, env: NullVal(),
}
for node_class, evaluator in EVALUATORS.items(): node_class.run = evaluator # node.run(env) is faster than a look-up in the table


def evaluate(astNode: Statement, env: Environment) -> RunTime:
    """ runs a node that has a line: a statement or a condition. The others only need node.run(env) """
    try: return astNode.run(env)
    except OverflowError: Error("le résultat est trop grand", astNode.line)
    except AlgoError as error:
        if error.line is None: error.line = astNode.line # the smallest part of the program that has one
        raise
