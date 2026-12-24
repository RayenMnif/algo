import operator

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

MAX_INDEX = 1_000_000 # a tableau grows up to the index, a huge one would fill the memory


def is_true(condition: Expression, env: Environment) -> bool:
    value = evaluate(condition, env)
    if value.type != BooleanValue: Error(f"une condition doit être vraie ou fausse, et non {describe(value)}")
    return value.value


def eval_if_statement(ifStmnt: ifStatement, env: Environment) -> RunTime:
    for condition, statement in ifStmnt.cases:
        if is_true(condition, env):
            return evaluate(statement, env)
    if ifStmnt.else_case:
        return evaluate(ifStmnt.else_case, env)
    return NullVal()


def eval_boolean_operation(bo: BooleanOperation, env: Environment) -> RunTime:
    # the right side is not evaluated when the left side is enough: i < long(ch) et ch[i] = "a"
    if bo.op == "et": return BooleanVal(is_true(bo.LeftOp, env) and is_true(bo.RightOp, env))
    if bo.op == "ou": return BooleanVal(is_true(bo.LeftOp, env) or is_true(bo.RightOp, env))
    return BooleanVal(compare(evaluate(bo.LeftOp, env), evaluate(bo.RightOp, env), bo.op))


def compare(left: RunTime, right: RunTime, op: str) -> bool:
    for value in [left, right]:
        if value.type in [MatriceValue, TableauValue]: Error(f"on ne peut pas comparer {value.type} entier, il faut choisir une case : T[i] ou M[i, j]")
        if value.type == RecordValue: Error("on ne peut pas comparer un enregistrement entier, il faut choisir un champ : e.nom")
    if op not in ["=", "!="] and (left.type != right.type or left.type not in [NumberValue, StringValue]):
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
        low = evaluate(first, env)
        if first is last:
            if compare(value, low, "="): return True
        elif compare(value, low, ">=") and compare(value, evaluate(last, env), "<="): return True
    return False


def eval_selon(selon: Selon, env: Environment) -> RunTime:
    value = evaluate(selon.selector, env)
    for choices, statement in selon.cases:
        if is_among(value, choices, env): return evaluate(statement, env)
    return evaluate(selon.else_case, env) if selon.else_case else NullVal()


def eval_binary_operation(binop: BinaryOperation, env: Environment) -> RunTime:
    left = evaluate(binop.LeftOp, env)
    right = evaluate(binop.RightOp, env)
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
    if op == "+": result = left + right
    elif op == "-": result = left - right
    elif op == "*": result = left * right
    elif op == "/":
        try: result = left / right
        except OverflowError: Error("le résultat de la division est trop grand")
    elif op == "mod": result = left % right
    elif op == "div": result = left // right
    return NumberVal(result)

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
    return assign_to(assig.var, evaluate(assig.value, env), env)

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
        evaluate(loop.stmnt, env)
        while not is_true(loop.condition, env):
            evaluate(loop.stmnt, env)
    else:
        while is_true(loop.condition, env):
            evaluate(loop.stmnt, env)
    return NullVal()

def eval_for_loop(loop: forLoop, env: Environment) -> RunTime:
    interval = [evaluate(num, env) for num in loop.interval]
    if any(num.type != NumberValue for num in interval): Error("les bornes et le pas de la boucle 'Pour' doivent être des nombres")
    i = interval[0].value
    pas = interval[2].value if len(interval) == 3 else 1
    if pas == 0 or pas % 1 != 0: Error(f"le pas de la boucle 'Pour' doit être un entier différent de 0, et non {pas}")
    pas = int(pas) # 4 / 2 is 2.0
    while i <= interval[1].value if pas > 0 else i >= interval[1].value:
        env.assignVar(loop.var_name, NumberVal(i))
        evaluate(loop.stmnt, env)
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
    return caller.call([evaluate(arg, env) for arg in args], env) or NullVal()

def eval_call_expression(function: CallExpresstion, env: Environment) -> RunTime:
    name = function.callee.name
    caller = env.lookUpVar(name, "la fonction ou procédure", "")
    if caller.type == NativeFnvalue: return eval_native_call(function, caller, env)
    if caller.type not in [FunctionValue, ProcedureValue]: Error(f"'{name}' est {caller.type}, pas une fonction ou une procédure")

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
            value = place[key]
        else: value = evaluate(arg, env)
        if not type.accepts(value): Error(f"{name} : le paramètre '{param}' doit être {type}, et non {describe(value)}")
        func_env.variables[param] = copy_value(value) if value.type == RecordValue else value

    func_return, line = NullVal(), None
    try: evaluate(caller.body, func_env)
    except ReturnException as returned: func_return, line = returned.value, returned.line
    except RecursionError: Error(f"'{name}' s'appelle trop de fois : vérifiez la condition qui arrête la récursivité")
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
    if node.type != NodeIndentifier: return evaluate(node, env)
    return env.lookUpVar(node.name, advice=", il faut la déclarer avec son type avant 'Début'")

def eval_ds_call(call: DsCall, env: Environment) -> RunTime:
    ds = eval_container(call.callee, env)
    if ds.type == StringValue:
        name = label(call.callee)
        index = evaluate(call.args[0], env).value
        if len(call.args) != 1: Error(f"'{name}' est une chaîne, il faut un seul indice : {name}[i]")
        if type(index) is not int or not 0 <= index < len(ds.value):
            Error(f"l'indice {index} est en dehors de la chaîne '{name}'" + (f", ses indices vont de 0 à {len(ds.value) - 1}" if ds.value else " qui est vide"))
        return StringVal(ds.value[index])
    cells, i = locate_cell(call, ds, env)
    return cells[i]

def locate_cell(call: DsCall, ds: RunTime, env: Environment) -> tuple[list[RunTime], int]:
    """ returns the list holding the cell and the index in it, missing cells are created """
    name = label(call.callee)
    if ds.type not in [MatriceValue, TableauValue]: Error(f"'{name}' est {ds.type}, pas un tableau")
    if ds.type == MatriceValue and len(call.args) != 2: Error(f"'{name}' est une matrice, il faut deux indices : {name}[ligne, colonne]")
    if ds.type == TableauValue and len(call.args) != 1: Error(f"'{name}' est un tableau, il faut un seul indice : {name}[i]")
    indexes = [evaluate(arg, env) for arg in call.args]
    for index in indexes:
        if type(index.value) is not int or index.value < 0:
            Error(f"l'indice de '{name}' doit être un entier positif ou nul, et non {describe(index)}")
        if index.value > MAX_INDEX: Error(f"l'indice {index} de '{name}' est trop grand, le maximum est {MAX_INDEX}")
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
    raise ReturnException(evaluate(statement.value, env), statement.line)


EVALUATORS = {
    NodeProgram: eval_program,
    NodeBlockStatement: eval_block_statement,
    NodeDeclaration: eval_declaration,
    NodeFunction: eval_fonction,
    NodeProcedure: eval_procedure,
    NodeReturn: eval_return,
    NodeAssignment: eval_assignment,
    NodeIfStatement: eval_if_statement,
    NodeSelon: eval_selon,
    NodeLoopTantqueRepeter: eval_loop_tantque_repeter,
    NodeForLoop: eval_for_loop,
    NodeBinaryOperation: eval_binary_operation,
    NodeBooleanOperation: eval_boolean_operation,
    NodeCallExpresstion: eval_call_expression,
    NodeIndentifier: eval_Var,
    NodeDSCall: eval_ds_call,
    NodeField: lambda node, env: locate_field(node, env)[node.name],
    NodeNot: lambda node, env: BooleanVal(not is_true(node.value, env)),
    NodeBelongs: lambda node, env: BooleanVal(is_among(evaluate(node.value, env), node.choices, env)),
    NodeReel: lambda node, env: NumberVal(node.value),
    NodeEntier: lambda node, env: NumberVal(node.value),
    NodeString: lambda node, env: StringVal(node.value),
    NodeNull: lambda node, env: NullVal(),
}


def evaluate(astNode: Statement, env: Environment) -> RunTime:
    try: return EVALUATORS[astNode.type](astNode, env)
    except OverflowError: Error("le résultat est trop grand", astNode.line)
    except AlgoError as error:
        if error.line is None: error.line = astNode.line # the smallest part of the program that has one
        raise
