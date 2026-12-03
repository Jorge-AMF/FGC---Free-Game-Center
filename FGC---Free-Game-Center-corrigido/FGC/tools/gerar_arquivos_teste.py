# Gera os arquivos usados nos testes manuais (pasta arquivos_teste).
# Rode na pasta do projeto: python tools/gerar_arquivos_teste.py
import os
import zipfile

pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arquivos_teste")
os.makedirs(pasta, exist_ok=True)


def arquivo_com_tamanho(nome, tamanho):
    with open(os.path.join(pasta, nome), "wb") as f:
        restante = tamanho
        while restante > 0:
            parte = min(restante, 1024 * 1024)
            f.write(b"0" * parte)
            restante -= parte


with zipfile.ZipFile(os.path.join(pasta, "jogo_5mb.zip"), "w") as z:
    z.writestr("leia-me.txt", "0" * (5 * 1024 * 1024))
arquivo_com_tamanho("limite.zip", 104_857_600)        # exatamente 100 MB (CT09: aceita)
arquivo_com_tamanho("acima_limite.zip", 104_857_601)  # 1 byte a mais (CT09: recusa)
with open(os.path.join(pasta, "programa.exe"), "w") as f:
    f.write("arquivo falso so para testar a recusa de .exe")
print("Arquivos criados em:", os.path.abspath(pasta))
