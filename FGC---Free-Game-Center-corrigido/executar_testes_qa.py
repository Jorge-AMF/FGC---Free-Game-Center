"""Script multiplataforma para executar a suíte completa de testes QA e medir cobertura."""
import os
import subprocess
import sys
import webbrowser


def main():
    raiz = os.path.dirname(os.path.abspath(__file__))
    pasta_fgc = os.path.join(raiz, "FGC")
    os.chdir(pasta_fgc)

    print("=" * 65)
    print("  FGC - Free Game Center | Executor Automatizado de Testes QA")
    print("=" * 65)

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-v",
        "--cov=app",
        "--cov=validacoes",
        "--cov=capas",
        "--cov=exemplos",
        "--cov=biblioteca",
        "--cov=rastro",
        "--cov-branch",
        "--cov-report=term-missing",
        "--cov-report=html",
    ]

    resultado = subprocess.run(cmd)

    relatorio_html = os.path.join(pasta_fgc, "htmlcov", "index.html")
    if resultado.returncode == 0:
        print("\n[OK] Todos os testes passaram com sucesso!")
        print(f"[OK] Relatório HTML gerado em: {relatorio_html}")
        if "--abrir-html" in sys.argv and os.path.exists(relatorio_html):
            webbrowser.open(f"file:///{relatorio_html.replace(os.sep, '/')}")
    else:
        print(f"\n[ERRO] A execução de testes retornou código {resultado.returncode}.")

    sys.exit(resultado.returncode)


if __name__ == "__main__":
    main()

