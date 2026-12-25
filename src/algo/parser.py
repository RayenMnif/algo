from collections import deque
from algo.errors import Error
from algo.lexer import *
from algo.nodes import *
from algo.values import FileValue, MatriceValue, NumberVal, RecordValue, StringVal, TableauValue, Type, VarValues


# what ends a block -> what opens it
CLOSERS = {TT_finsi: "Si", TT_elif: "Si", TT_else: "Si", TT_finselon: "Selon", TT_fintanque: "Tant que",
           TT_jusqua: "Répéter", TT_finpour: "Pour", TT_Fin: "Début"}

# "pas" is also a common name for a variable
NAMES = [TT_Indentifier, TT_pas]

# a value must follow these
BEFORE_VALUE = [TT_Asignment, TT_BinaryOperator, TT_BooleanOperator, TT_Non, TT_OpenParen, TT_OpenBrace, TT_OpenSet,
                TT_Comma, TT_Range, TT_if, TT_elif, TT_tantque, TT_jusqua, TT_selon, TT_Retourner, TT_pas]


class Parser:
    for_line = None # of the last 'Pour'

    def __init__(self, code: str) -> None:
        self.tokens = deque(Lexer(code).tokinze())
        self.first = self.last = self.tokens[0] # self.last: the token read by the last advance()
        self.last_comma_line = None # of the last comma between two statements
        self.types = {name: Type(name, kind) for name, kind in VarValues.items()}

    def produce_ast(self) -> Program:
        program: Program = Program([])
        while (self.tokens[0].type != TT_EOF):
           if self.tokens[0].type == TT_Algorithme: program.body += self.parse_algorithme()
           elif self.is_type_definition(): self.parse_type_definition()
           elif self.is_declaration(): program.body.append(Declaration(self.parse_parameter()))
           else: program.body.append(self.parse_statement())
        for type in self.types.values():
            if not type.kind: Error(f"le type '{type.name}' n'existe pas{suggest(type.name, self.known_types())}", type.line)
        return program

    def known_types(self) -> list[str]:
        return [type.name for type in self.types.values() if type.kind]

    def parse_algorithme(self) -> list[Statement]:
        self.advance()
        self.parse_name("le nom de l'algorithme après 'Algorithme'")
        return self.parse_body()

    def parse_body(self) -> list[Statement]:
        """ [types and declarations] debut ... fin """
        variables = []
        while self.tokens[0].type != TT_Debut:
            if self.is_type_definition(): self.parse_type_definition()
            elif self.is_declaration(): variables += self.parse_parameter()
            elif self.tokens[0].type in NAMES and self.tokens[1].type == TT_Indentifier:
                Error(f"il manque ':' entre '{self.tokens[0].text}' et son type", self.tokens[0].line)
            else: self.missing("'Début'")
        opening = self.advance()
        statement = self.parse_block_statement([TT_Fin], opening, "Fin")
        self.advance()
        return [Declaration(variables), *statement.body]

    def advance(self) -> Token:
        self.last = self.tokens.popleft()
        return self.last

    def next_is(self, type: str, values: list[str]) -> bool:
        return self.tokens[0].type == type and self.tokens[0].value in values

    # --- errors ---
    def missing(self, what: str) -> None:
        """ the mistake is where the last token ends, the next one can be many lines below """
        found = self.tokens[0]
        instead = f", '{found.text}' trouvé à la place" if found.type != TT_EOF and found.line == self.last.line else ""
        Error(f"il manque {what}{instead}", self.last.line)

    def expect(self, type: str, what: str) -> Token:
        if self.tokens[0].type != type: self.missing(what)
        return self.advance()

    def check_open(self, opening: Token, closing: str) -> None:
        """ the next token must not end another block """
        token = self.tokens[0]
        if token.type not in [*CLOSERS, TT_Algorithme, TT_EOF]: return
        place = "à la fin du programme" if token.type == TT_EOF else f"avant '{token.text}' de la ligne {token.line}"
        Error(f"'{opening.text}' n'est pas fermé, il manque '{closing}' {place}", opening.line)

    def unexpected(self) -> None:
        token = self.tokens[0]
        if self.last.value == token.value == "=": Error("l'égalité s'écrit avec un seul '='", token.line)
        if token is not self.first and self.last.type in BEFORE_VALUE: Error(f"il manque une valeur après '{self.last.text}'", self.last.line)
        if token.type == TT_Debut: Error("il manque 'Algorithme' et un nom avant 'Début'", token.line)
        if token.type in CLOSERS: Error(f"'{token.text}' n'a pas de '{CLOSERS[token.type]}' ouvert avant lui", token.line)
        Error(f"'{token.text}' n'est pas à sa place ici", token.line)

    def check_statement(self, statement: Statement, line: int) -> None:
        """ a value alone does nothing: it is a forgotten "←", "()" or a misspelled keyword """
        if statement.type == NodeBooleanOperation and statement.op == "=" and statement.LeftOp.type in TARGETS:
            Error("'=' compare deux valeurs, pour donner une valeur utilisez '←' (ou '<-')", line)
        if statement.type == NodeIndentifier:
            if self.tokens[0].type in [TT_Colon, TT_Comma]: Error(f"la déclaration de '{statement.name}' doit être avant 'Début'", line)
            hint = suggest(statement.name, KEYWORDS) or " : il manque '←' pour lui donner une valeur, ou des parenthèses pour l'appeler"
            Error(f"'{statement.name}' seul n'est pas une instruction{hint}", line)
        if statement.type in [*TARGETS, NodeString, NodeEntier, NodeReel]:
            if self.last_comma_line == line: Error("un nombre à virgule s'écrit avec un point : 1.5", line)
            Error("une valeur seule n'est pas une instruction, voulez-vous l'afficher avec Écrire(...) ?", line)

    # --- statements ---
    def parse_statement(self) -> Statement:
        start = self.tokens[0]
        statement = self.parse_expression()
        statement.line = start.line
        if statement.type == NodeCallExpresstion: statement.alone = True
        # the prompt shows the value of an expression typed alone
        if start is not self.first or self.tokens[0].type != TT_EOF: self.check_statement(statement, start.line)
        if self.tokens[0].type == TT_Comma: self.last_comma_line = self.advance().line # T[0] ← 1, T[1] ← 2
        return statement

    def parse_block_statement(self, end_parsing_array: list[str], opening: Token, closing: str) -> BlockStatemnt:
        blockStatemnt = BlockStatemnt([])
        while self.tokens[0].type not in end_parsing_array:
            self.check_open(opening, closing)
            blockStatemnt.body.append(self.parse_statement())
        return blockStatemnt

    def parse_condition(self) -> Expression:
        line = self.tokens[0].line
        condition = self.parse_boolean_expression()
        condition.line = line
        return condition

    def parse_expression(self) -> Expression:
        return self.parse_assignment_expressions()

    def parse_assignment_expressions(self):
        left = self.parse_boolean_expression()
        if self.tokens[0].type == TT_Asignment:
            if left.type not in TARGETS:
                Error("à gauche de '←' il faut une variable, une case T[i] ou un champ e.nom", self.last.line)
            self.advance()
            right = self.parse_assignment_expressions()
            left = Assignment(left, right)
        return left

    # priority, from weakest to strongest: ou, et, non, comparisons
    def parse_boolean_expression(self) -> Expression:
        return self.parse_boolean_level(["ou"], self.parse_et_expression)

    def parse_et_expression(self) -> Expression:
        return self.parse_boolean_level(["et"], self.parse_non_expression)

    def parse_non_expression(self) -> Expression:
        if self.tokens[0].type != TT_Non: return self.parse_comparison_expression()
        self.advance()
        return Not(self.parse_non_expression())

    def parse_comparison_expression(self) -> Expression:
        left = self.parse_boolean_level(["<", "<=", ">", ">=", "=", "!="], self.parse_additive_expressions)
        if not self.next_is(TT_BooleanOperator, ["appartient", "dans"]) or not self.continues_expression(): return left
        self.advance()
        if self.tokens[0].type not in [TT_OpenBrace, TT_OpenSet]: self.missing("un intervalle [1..9] ou un ensemble {1, 2} après '∈'")
        opening = self.advance().type
        choices = self.parse_choices()
        if opening == TT_OpenBrace: self.expect(TT_CloseBrace, "']' à la fin de l'intervalle")
        else: self.expect(TT_CloseSet, "'}' à la fin de l'ensemble")
        return Belongs(left, choices)

    def parse_choices(self) -> list[tuple[Expression, Expression]]:
        """ v1, v2, v3 .. v4 """
        choices = []
        while not choices or self.tokens[0].type == TT_Comma and self.advance():
            first = last = self.parse_additive_expressions()
            if self.tokens[0].type == TT_Range:
                self.advance()
                last = self.parse_additive_expressions()
            choices.append((first, last))
        return choices

    def continues_expression(self) -> bool:
        """ a new line with a ':' is the next Selon case, even if it starts with '-' """
        first = self.tokens[0]
        if first.line == self.last.line: return True
        for token in self.tokens:
            if token.line != first.line: break
            if token.type == TT_Colon: return False
        return True

    def parse_boolean_level(self, operators: list[str], parse_operand) -> Expression:
        left = parse_operand()
        while self.next_is(TT_BooleanOperator, operators) and self.continues_expression():
            op = self.advance().value
            left = BooleanOperation(left, parse_operand(), op)
        return left

    def parse_additive_expressions(self) -> Expression:
        left = self.parse_multiplicitive_expressions()
        while self.next_is(TT_BinaryOperator, ["+", "-"]) and self.continues_expression():
            operator = self.advance().value
            right = self.parse_multiplicitive_expressions()
            left = BinaryOperation(left, right, operator)
        return left

    def parse_multiplicitive_expressions(self) -> Expression:
        left = self.parse_power_expression()
        while self.next_is(TT_BinaryOperator, ["*", "/", "mod", "div"]) and self.continues_expression():
            operator = self.advance().value
            right = self.parse_power_expression()
            left = BinaryOperation(left, right, operator)
        return left

    def parse_power_expression(self) -> Expression:
        """ as in maths: 2 ^ 3 ^ 2 is 2 ^ 9, and -2 ^ 2 is -4 """
        base = self.parse_call_expression()
        if not self.next_is(TT_BinaryOperator, ["^"]) or not self.continues_expression(): return base
        self.advance()
        return BinaryOperation(base, self.parse_power_expression(), "^")

    def parse_access(self) -> Expression:
        """ T[i], M[i, j], e.nom, and any chain of them: T[i].notes[0] """
        target = self.parse_primary_expressions()
        while target.type in TARGETS and self.tokens[0].type in [TT_OpenBrace, TT_Dot]:
            if self.advance().type == TT_Dot: target = Field(target, self.parse_name("le nom d'un champ après '.'"))
            else: target = DsCall(target, self.parse_indexes(target))
        return target

    def parse_call_expression(self) -> Expression:
        callee = self.parse_access()
        if self.tokens[0].type == TT_OpenParen and callee.type == NodeIndentifier and not self.starts_step():
            self.advance()
            args = self.parse_args()
            return CallExpresstion(callee, args)
        return callee

    def starts_step(self) -> bool:
        """ Pour i de 0 à n (Pas = 2): this is not a call of n """
        return self.last.line == self.for_line and self.tokens[1].type == TT_pas and self.tokens[2].value == "="

    def parse_indexes(self, target: Expression) -> list[Expression]:
        if self.tokens[0].type == TT_CloseBrace: Error(f"il manque l'indice de la case : {label(target)}[i]", self.last.line)
        indexes = [self.parse_expression()]
        while self.tokens[0].type == TT_Comma and self.advance(): indexes.append(self.parse_expression())
        self.expect(TT_CloseBrace, f"']' après l'indice de '{label(target)}'")
        if len(indexes) > 2: Error("une case a un indice T[i], ou deux indices M[i, j] dans une matrice", self.last.line)
        return indexes

    def parse_args(self) -> list[Expression]:
        args = []
        while self.tokens[0].type != TT_CloseParen:
            args.append(self.parse_assignment_expressions())
            if self.tokens[0].type != TT_Comma: break
            self.advance()
            if self.tokens[0].type == TT_CloseParen: self.unexpected()
        self.expect(TT_CloseParen, "la parenthèse fermante ')' ou une virgule")
        return args

    def parse_if_expression(self) -> Expression:
        opening = self.tokens[0]
        cases = []
        else_case = None
        while not cases or self.tokens[0].type == TT_elif:
            self.advance()
            condition = self.parse_condition()
            self.expect(TT_alors, "'Alors' après la condition")
            cases.append((condition, self.parse_block_statement([TT_elif, TT_else, TT_finsi], opening, "Fin Si")))
        if self.tokens[0].type == TT_else:
            self.advance()
            else_case = self.parse_block_statement([TT_finsi], opening, "Fin Si")
        self.advance()
        return ifStatement(cases, else_case)

    def parse_selon(self) -> Selon:
        opening = self.advance()
        selector = self.parse_expression()
        if self.tokens[0].type == TT_faire: self.advance()
        cases = []
        else_case = None
        while not self.ends_cases():
            self.check_open(opening, "Fin Selon")
            choices = self.parse_choices()
            self.expect(TT_Colon, "':' après les valeurs du 'Selon'")
            label_line = self.last.line
            block = BlockStatemnt([])
            while not self.ends_cases() and not self.starts_case(label_line):
                self.check_open(opening, "Fin Selon")
                block.body.append(self.parse_statement())
            cases.append((choices, block))
        if self.tokens[0].type == TT_else:
            self.advance()
            if self.tokens[0].type == TT_Colon: self.advance()
            else_case = self.parse_block_statement([TT_finselon], opening, "Fin Selon")
        self.advance()
        return Selon(selector, cases, else_case)

    def ends_cases(self) -> bool:
        """ "Fin Selon", "Sinon", or "Autres :" which means the same as "Sinon" """
        first = self.tokens[0]
        if first.type == TT_Indentifier and fold(first.value) == "autres" and self.tokens[1].type == TT_Colon: first.type = TT_else
        return first.type in [TT_else, TT_finselon]

    def starts_case(self, label_line: int) -> bool:
        """ a value, or a new line with a ':', is the next case of the 'Selon' """
        first = self.tokens[0]
        if first.type in [TT_Entier, TT_Reel, TT_String, TT_BinaryOperator]: return True # no statement starts with a value
        if first.line <= label_line or first.type not in [*NAMES, TT_Null, TT_OpenParen]: return False
        for token in self.tokens:
            if token.line != first.line: break
            if token.type == TT_Colon: return True
        return False

    def parse_tantque_loop(self):
        opening = self.advance()
        condition = self.parse_condition()
        self.expect(TT_faire, "'Faire' après la condition du 'Tant que'")
        statement = self.parse_block_statement([TT_fintanque], opening, "Fin Tant que")
        self.advance()
        return loopTantqueRepeter(condition, statement, True)

    def parse_repeter_loop(self):
        opening = self.advance()
        statement = self.parse_block_statement([TT_jusqua], opening, "Jusqu'à")
        self.advance()
        return loopTantqueRepeter(self.parse_condition(), statement, False)

    def parse_for_loop(self):
        opening = self.advance()
        self.for_line = opening.line
        name = self.parse_name("la variable après 'Pour'")
        if not self.skip_word("de"): self.missing(f"'de' : Pour {name} de 1 à 10 Faire")
        interval = [self.parse_additive_expressions()]
        if not self.skip_word("a"): self.missing(f"'à' : Pour {name} de 1 à 10 Faire")
        interval.append(self.parse_additive_expressions())
        in_parens = self.tokens[0].type == TT_OpenParen and self.advance() # (Pas = 2)
        if self.tokens[0].type == TT_pas:
            self.advance()
            if self.next_is(TT_BooleanOperator, ["="]): self.advance()
            interval.append(self.parse_additive_expressions())
            if in_parens: self.expect(TT_CloseParen, "la parenthèse fermante ')' après le pas")
        self.expect(TT_faire, "'Faire' à la fin de la ligne du 'Pour'")
        statement = self.parse_block_statement([TT_finpour], opening, "Fin Pour")
        self.advance()
        return forLoop(name, interval, statement)

    def parse_fonction(self) -> Expression:
        self.advance()
        callee = Indentifier(self.parse_name("le nom de la fonction"))
        parameters = self.parse_parameters_list(callee.name)
        self.expect(TT_Colon, "':' et le type du résultat (si rien n'est retourné, utilisez 'Procédure')")
        return_type = self.parse_type()
        return Function(callee, parameters, return_type, BlockStatemnt(self.parse_body()))

    def parse_procedure(self) -> Expression:
        self.advance()
        callee = Indentifier(self.parse_name("le nom de la procédure"))
        parameters = self.parse_parameters_list(callee.name)
        return Procedure(callee, parameters, BlockStatemnt(self.parse_body()))

    def parse_parameters_list(self, name: str) -> list[tuple[str, Type, bool]]:
        self.expect(TT_OpenParen, f"'(' après '{name}'")
        parameters = []
        if self.tokens[0].type != TT_CloseParen:
            parameters += self.parse_parameter()
            while self.tokens[0].type == TT_Comma and self.advance(): parameters += self.parse_parameter()
        self.expect(TT_CloseParen, "la parenthèse fermante ')' après les paramètres")
        return parameters

    def parse_parameter(self) -> list[tuple[str, Type, bool]]:
        """ a, @b : entier """
        names = []
        while not names or self.tokens[0].type == TT_Comma and self.advance():
            by_reference = self.tokens[0].type == TT_At
            if by_reference: self.advance()
            names.append((self.parse_name("un nom"), by_reference))
        self.expect(TT_Colon, f"':' et le type de '{names[-1][0]}'")
        if self.tokens[0].value == "=": Error("pour donner une valeur utilisez '←' (ou '<-'), pas ':='", self.last.line)
        type = self.parse_type()
        return [(name, type, by_reference) for name, by_reference in names]

    def parse_name(self, what: str) -> str:
        token = self.tokens[0]
        if token.type in NAMES: return self.advance().value
        if isinstance(token.value, str) and token.value in KEYWORDS and token.type != TT_String and token.line == self.last.line:
            Error(f"'{token.text}' est un mot du langage, choisissez un autre nom", token.line)
        self.missing(what)

    # --- types ---
    def is_declaration(self) -> bool:
        return self.tokens[0].type in NAMES and self.tokens[1].type in [TT_Colon, TT_Comma]

    def is_type_definition(self) -> bool:
        """ Nom = Tableau..., Nom = Enregistrement..., Nom = Fichier... """
        return (self.tokens[0].type in NAMES and self.tokens[1].value == "=" and self.tokens[2].type == TT_Indentifier
                and fold(self.tokens[2].value) in ["tableau", "enregistrement", "fichier"])

    def parse_type_definition(self) -> None:
        name = self.advance().value
        self.advance() # =
        opening = self.tokens[0]
        if self.skip_word("enregistrement"):
            type = Type(name, RecordValue, fields={})
            while self.tokens[0].type != TT_Fin:
                self.check_open(opening, "Fin")
                type.fields.update({field: field_type for field, field_type, _ in self.parse_parameter()})
            end = self.advance()
            if self.tokens[0].value == name and self.tokens[0].line == end.line: self.advance() # Fin Nom
        else: type = self.parse_type()
        # filled in place: a type can be used above its definition
        self.use_type(name).define(type)

    def use_type(self, name: str) -> Type:
        type = self.types.setdefault(fold(name), Type(name, None))
        if not type.line: type.line = self.last.line
        return type

    def parse_type(self) -> Type:
        if self.tokens[0].type != TT_Indentifier or self.tokens[0].line != self.last.line: self.missing("un type (Entier, Réel, Chaîne, Booléen...)")
        name = self.advance().value
        word = fold(name)
        if word == "chaine" and self.skip_de():
            if not self.skip_word("caracteres") and not self.skip_word("caractere"): self.missing("'caractères' après 'Chaîne de'")
        elif word == "fichier":
            if self.skip_word("texte"): return self.types["texte"]
            if self.skip_de(): return Type(name, FileValue, self.parse_type())
        elif word == "tableau" and self.skip_de():
            # the sizes are read but not used: a tableau grows on its own
            kind = TableauValue
            self.parse_primary_expressions()
            if self.skip_word("lignes"):
                kind = MatriceValue
                if self.tokens[0].type == TT_EOF: self.missing("'*' : Tableau de 3 lignes * 4 colonnes Entier")
                self.advance() # * or x
                self.parse_primary_expressions()
                if not self.skip_word("colonnes"): self.missing("'colonnes' : Tableau de 3 lignes * 4 colonnes Entier")
            self.skip_de()
            return Type(name, kind, self.parse_type())
        elif word == "tableau" and self.tokens[0].type == TT_Entier: self.missing("'de' : Tableau de 100 Entier")
        return self.use_type(name)

    def skip_de(self) -> bool:
        """ "de", or the "d'" of "d'entiers" """
        token = self.tokens[0]
        if token.type == TT_Indentifier and token.value[:2] in ["d'", "d’"]:
            token.value = token.value[2:]
            return True
        return self.skip_word("de")

    def skip_word(self, word: str) -> bool:
        found = self.tokens[0].type == TT_Indentifier and fold(self.tokens[0].value) == word
        if found: self.advance()
        return found

    def parse_return_statement(self):
        self.advance()
        return ReturnStatement(self.parse_expression())

    def parse_primary_expressions(self) -> Expression:
        token_type = self.tokens[0].type
        if token_type == TT_Reel: return Reel(NumberVal(float(self.advance().value)))
        if token_type == TT_Entier: return Entier(NumberVal(int(self.advance().value)))
        elif token_type in NAMES: return Indentifier(self.advance().value)
        elif token_type == TT_String: return String(StringVal(self.advance().value))
        elif token_type == TT_OpenParen:
            self.advance()
            value = self.parse_expression()
            self.expect(TT_CloseParen, "la parenthèse fermante ')'")
            return value
        elif token_type == TT_BinaryOperator and self.tokens[0].value == "-":
            self.advance()
            return BinaryOperation(Entier(NumberVal(0)), self.parse_power_expression(), "-")
        elif token_type == TT_if:
            return self.parse_if_expression()
        elif token_type == TT_selon: return self.parse_selon()
        elif token_type == TT_Null:
            return Null(self.advance().value)
        elif token_type == TT_tantque: return self.parse_tantque_loop()
        elif token_type == TT_repeter: return self.parse_repeter_loop()
        elif token_type == TT_pour: return self.parse_for_loop()
        elif token_type == TT_fonction: return self.parse_fonction()
        elif token_type == TT_Procedure: return self.parse_procedure()
        elif token_type == TT_Retourner: return self.parse_return_statement()
        else: self.unexpected()
