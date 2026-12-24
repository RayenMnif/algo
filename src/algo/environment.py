from algo.errors import Error
from algo.lexer import KEYWORDS, fold, suggest
from algo.values import RunTime


class NativeNames(dict):
    """ the built-in names, found under any spelling: Long, Écrire, RacineCarré... """
    def __contains__(self, name) -> bool: return super().__contains__(fold(name))
    def __getitem__(self, name) -> RunTime: return super().__getitem__(fold(name))
    def __setitem__(self, name, value) -> None: super().__setitem__(fold(name), value)


class Environment:
    def __init__(self, parent = None, is_function = False) -> None:
        self.parent : Environment | None = parent
        self.is_function = is_function
        self.variables: dict[str, RunTime] = {}

    def lookUpVar(self, var_name: str, what: str = "la variable", advice: str | None = None) -> RunTime:
        env = self
        while env:
            if var_name in env.variables: return env.variables[var_name]
            env = env.parent
        env, names = self, [*KEYWORDS]
        while env: names, env = names + [*env.variables], env.parent
        if advice is None: advice = f" : donnez-lui d'abord une valeur, {var_name} ← ..."
        Error(f"{what} '{var_name}' n'existe pas{suggest(var_name, names) or advice}")

    def assignVar(self, var_name: str, value: RunTime) -> RunTime:
        env = self.get_scope(var_name)
        if env:
            env.variables[var_name] = value
        else:
            self.variables[var_name] = value
        return value

    def available(self, var_name: str):
        if var_name in self.variables: return True
        if self.parent == None: return False
        return self.parent.available(var_name)


    def get_scope(self, var_name: str):
        if var_name in self.variables: return self
        if self.parent == None or self.is_function: return None # a function never writes outside itself
        return self.parent.get_scope(var_name)
