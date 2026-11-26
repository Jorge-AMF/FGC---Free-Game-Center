import os


def rastro(mensagem):
    """Modo demonstração: com FGC_DEMO=1, mostra no console por onde o código está passando."""
    if os.environ.get("FGC_DEMO") == "1":
        try:
            print("[FGC] " + mensagem, flush=True)
        except UnicodeEncodeError:
            print("[FGC] " + mensagem.encode("ascii", "replace").decode(), flush=True)
