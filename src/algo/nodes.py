# Nodes
NodeDSCall = "DataStructureCall"
NodeReturn = "Retourner"
NodeString = "ChaineDeCaractere"
NodeLoopTantqueRepeter = "Boucle"
NodeForLoop = "BouclePour"
NodeBlockStatement = "BlockStatemnt"
NodeIfStatement = "IfStatment"
NodeCallExpresstion = "CallExpresstion"
NodeNull = "Nulle"
NodeProgram = "Program"
NodeBinaryOperation = "BinaryOperation"
NodeAssignment = "Assignment"
NodeReel = "Réel"
NodeEntier = "Entier"
NodeBooleanOperation = "BooleanOperation"
NodeIndentifier = "Indentifier"
NodeFunction = "Fonction"
NodeProcedure = "Procedure"
NodeNot = "Non"
NodeBelongs = "Appartient"
NodeSelon = "Selon"
NodeDeclaration = "Declaration"
NodeField = "Champ"

# what can receive a value
TARGETS = [NodeIndentifier, NodeDSCall, NodeField]


def label(target) -> str:
    """ how a target is called in the error messages """
    if target.type == NodeDSCall: return f"{label(target.callee)}[...]"
    if target.type == NodeField: return f"{label(target.record)}.{target.name}"
    return target.name


class Statement:
    line = None # set by the parser on the statements and the conditions, for the error messages
    def __init__(self, type: str) -> None:
       self.type = type


class Expression(Statement):
    pass

class Program(Statement):
    def __init__(self, body: list[Statement]) -> None:
        self.body = body
        super().__init__(NodeProgram)

class BlockStatemnt(Statement):
    def __init__(self, body: list[Statement]) -> None:
        self.body = body
        super().__init__(NodeBlockStatement)

class ReturnStatement(Statement):
    def __init__(self, value: Expression) -> None:
        self.value = value
        super().__init__(NodeReturn)

class BooleanOperation(Expression):
    def __init__(self, LeftOp: Expression, RightOp: Expression, Op: str) -> None:
        self.LeftOp = LeftOp
        self.RightOp = RightOp
        self.op = Op
        super().__init__(NodeBooleanOperation)



class BinaryOperation(Expression):
    def __init__(self, LeftOp: Expression, RightOp: Expression, Op: str) -> None:
        self.LeftOp = LeftOp
        self.RightOp = RightOp
        self.op = Op
        super().__init__(NodeBinaryOperation)


class Reel(Expression):
    def __init__(self, value: float) -> None:
        self.value = value
        super().__init__(NodeReel)

class Entier(Expression):
    def __init__(self, value: int) -> None:
        self.value = value
        super().__init__(NodeEntier)



class String(Expression):
    def __init__(self, value: str) -> None:
        self.value = value
        super().__init__(NodeString)

class Indentifier(Expression):
    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(NodeIndentifier)


class Assignment(Expression):
    def __init__(self, var: Expression, value: Expression) -> None:
        super().__init__(NodeAssignment)
        self.var = var
        self.value = value


class Null(Expression):
    def __init__(self, name: str) -> None:
        super().__init__(NodeNull)
        self.name = name


class Function(Expression):
    def __init__(self, callee: Expression, parameters: list[tuple[Indentifier, str]], return_type: str, statement: BlockStatemnt) -> None:
        super().__init__(NodeFunction)
        self.callee = callee
        self.parameters = parameters
        self.return_type = return_type
        self.statement = statement


class Procedure(Statement):
    def __init__(self, callee: Expression,  parameters: list[tuple[Indentifier, Indentifier]], statement: BlockStatemnt) -> None:
        super().__init__(NodeProcedure)
        self.callee = callee
        self.parameters = parameters
        self.statement = statement


class ifStatement(Expression):
    def __init__(self, cases: list[Expression],  else_case: BlockStatemnt | None) -> None:
        super().__init__(NodeIfStatement)
        self.cases = cases
        self.else_case = else_case


class loopTantqueRepeter(Statement):
    def __init__(self, condition: Expression, stmnt: BlockStatemnt, tant_que: bool) -> None:
        super().__init__(NodeLoopTantqueRepeter)
        self.condition = condition
        self.stmnt = stmnt
        self.tant_que = tant_que


class forLoop(Statement):
    def __init__(self,var_name: str, interval: list[Expression], stmnt: BlockStatemnt) -> None:
        super().__init__(NodeForLoop)
        self.var_name = var_name
        self.interval = interval
        self.stmnt = stmnt


class CallExpresstion(Expression):
    def __init__(self,callee: Expression, args: list[Expression]) -> None:
        super().__init__(NodeCallExpresstion)
        self.callee = callee
        self.args = args


class DsCall(Expression):
    def __init__(self,callee: Expression, args: list[Expression]) -> None:
        super().__init__(NodeDSCall)
        self.callee = callee
        self.args = args


class Field(Expression):
    """ record.name """
    def __init__(self, record: Expression, name: str) -> None:
        super().__init__(NodeField)
        self.record = record
        self.name = name


class Not(Expression):
    def __init__(self, value: Expression) -> None:
        super().__init__(NodeNot)
        self.value = value


class Belongs(Expression):
    """ value ∈ choices, each choice is (first, last), the same expression twice for a single value """
    def __init__(self, value: Expression, choices: list[tuple[Expression, Expression]]) -> None:
        super().__init__(NodeBelongs)
        self.value = value
        self.choices = choices


class Selon(Statement):
    def __init__(self, selector: Expression, cases: list[tuple[list, BlockStatemnt]], else_case: BlockStatemnt | None) -> None:
        super().__init__(NodeSelon)
        self.selector = selector
        self.cases = cases
        self.else_case = else_case


class Declaration(Statement):
    def __init__(self, variables: list[tuple[str, str, bool]]) -> None:
        super().__init__(NodeDeclaration)
        self.variables = variables
