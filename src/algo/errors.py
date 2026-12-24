class AlgoError(Exception):
    """ a mistake in the student's program, `line` is None until the parser or evaluate() knows it """
    def __init__(self, message: str, line: int | None = None) -> None:
        super().__init__(message)
        self.line = line

    def report(self, source: str) -> str:
        """ the message, with the line of the program it is about """
        if self.line is None: return f"Erreur : {self}"
        code = source.split("\n")[self.line - 1].strip()
        return f"Erreur à la ligne {self.line} : {self}\n\n    {self.line} | {code}"


def Error(message: str, line: int | None = None) -> None:
    raise AlgoError(message, line)
