from sys import argv, exit, setrecursionlimit

from algo import __version__
from algo.builtins import setup_global_env
from algo.errors import AlgoError
from algo.interpreter import evaluate
from algo.parser import Parser
from algo.values import NullValue


def main():

    if len(argv) == 2 and argv[1] == "--version":
        print(f"algo {__version__}")
        exit(0)

    setrecursionlimit(10000) # one Algo call uses several Python calls

    env = setup_global_env()

    if len(argv) not in [2, 1]:
        print("Usage: algo [script]")
        exit(1)

    if len(argv) == 2:
        try:
            with open(argv[1], "r", encoding="utf-8-sig") as script:
                src = script.read()
                program = Parser(src).produce_ast()
                evaluate(program, env)
        except AlgoError as error: exit(error.report(src))
        except RecursionError: exit("Erreur : le programme est trop imbriqué")
        except FileNotFoundError: exit(f"Erreur : le fichier '{argv[1]}' n'existe pas")
        except UnicodeDecodeError: exit(f"Erreur : le fichier '{argv[1]}' n'est pas un texte UTF-8")
        except OSError as error: exit(f"Erreur : impossible de lire le fichier '{argv[1]}' ({error.strerror})")
        except KeyboardInterrupt: exit(0)

    else:
        print(""" 
         ▄▄▄       ██▓      ▄████  ▒█████  
        ▒████▄    ▓██▒     ██▒ ▀█▒▒██▒  ██▒
        ▒██  ▀█▄  ▒██░    ▒██░▄▄▄░▒██░  ██▒
        ░██▄▄▄▄██ ▒██░    ░▓█  ██▓▒██   ██░
        ▓█   ▓██▒░██████▒░▒▓███▀▒░ ████▓▒░
        ▒▒   ▓▒█░░ ▒░▓  ░ ░▒   ▒ ░ ▒░▒░▒░ 
         ▒   ▒▒ ░░ ░ ▒  ░  ░   ░   ░ ▒ ▒░ 
         ░   ▒     ░ ░   ░ ░   ░ ░ ░ ░ ▒  
             ░  ░    ░  ░      ░     ░ ░  
                                          
     Pseudo-code interpreter for Tunisian high schools

    Type "exit", "quit" to quit 
         "help", "credits" for more information

    Algo v""" + __version__ + """ (Beta)
    """)
        while True:
            try:
                prompt = input(">> ")
                if prompt.upper() in ["EXIT", "QUIT"]: exit()
                if prompt.upper() == "CREDITS":
                    print("project by Rayen Mnif")
                    continue
                if prompt.upper() == "HELP":
                    print("https://github.com/RayenMnif/algo/tree/main/docs")
                    continue
                program = Parser(prompt).produce_ast()
                result = evaluate(program, env)
                if result.type != NullValue: print(result)
            except AlgoError as error:
                print(f"Erreur : {error}")
            except RecursionError:
                print("Erreur : le programme est trop imbriqué")
            except KeyboardInterrupt:
                exit()
            except EOFError:
                exit()


if __name__ == "__main__":
    main()
