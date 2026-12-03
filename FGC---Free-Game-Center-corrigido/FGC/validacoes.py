# Regras de validação do FGC. São funções pequenas e separadas de propósito:
# assim dá para testá-las sozinhas (testes de unidade, caixa-branca).
import re
import zipfile

from rastro import rastro

LIMITE_BYTES = 100 * 1024 * 1024  # 104.857.600 bytes = 100 MB (RN04)


# RN08: provedores de e-mail aceitos (para editar a lista, basta mexer aqui)
DOMINIOS_PERMITIDOS = ["gmail.com", "outlook.com", "hotmail.com", "icloud.com",
                       "proton.me", "protonmail.com", "tuta.com", "tutanota.com"]
FORMATO_EMAIL = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def validar_email(email):
    """RN08: formato de e-mail válido e domínio de um provedor aceito."""
    email = (email or "").strip().lower()
    ok = bool(FORMATO_EMAIL.match(email)) and email.split("@")[-1] in DOMINIOS_PERMITIDOS
    rastro("validar_email: '%s' tem formato valido e provedor aceito? %s" % (email, "sim" if ok else "nao"))
    return ok


def validar_senha(senha):
    """RN02: mínimo de 8 caracteres, com maiúscula, minúscula, número e caractere especial."""
    senha = senha or ""
    tem = {"maiuscula": any(c.isupper() for c in senha),
           "minuscula": any(c.islower() for c in senha),
           "numero": any(c.isdigit() for c in senha),
           "especial": any(not c.isalnum() and not c.isspace() for c in senha)}
    ok = len(senha) >= 8 and all(tem.values())
    detalhe = ", ".join("%s=%s" % (nome, "sim" if v else "nao") for nome, v in tem.items())
    rastro("validar_senha: %d caracteres, %s -> %s" % (len(senha), detalhe, "aceita" if ok else "recusada"))
    return ok


def validar_extensao(nome_arquivo):
    """RN03: só aceita arquivos .zip."""
    ok = (nome_arquivo or "").lower().endswith(".zip")
    rastro("validar_extensao: '%s' termina em .zip? %s" % (nome_arquivo, "sim" if ok else "nao"))
    return ok


def validar_tamanho(tamanho):
    """RN04: o arquivo precisa ter conteúdo e no máximo 100 MB."""
    ok = 0 < tamanho <= LIMITE_BYTES
    rastro("validar_tamanho: %d bytes (limite %d) -> %s" % (tamanho, LIMITE_BYTES, "aceito" if ok else "recusado"))
    return ok


def validar_titulo(titulo):
    """RN05: o título é obrigatório."""
    ok = bool((titulo or "").strip())
    rastro("validar_titulo: preenchido? %s" % ("sim" if ok else "nao"))
    return ok


CATEGORIAS = ["Ação", "Aventura", "Estratégia", "Simulação", "Puzzle", "Outros"]


def validar_categoria(categoria):
    """Extensão do RF04: aceita só categorias da lista; qualquer outra vira 'Outros'."""
    return categoria if categoria in CATEGORIAS else "Outros"


def validar_nota(nota):
    """RN09: avaliação por estrelas deve ser um número inteiro de 1 a 5."""
    try:
        if isinstance(nota, bool):
            ok = False
        else:
            valor = int(str(nota).strip())
            ok = 1 <= valor <= 5
    except (ValueError, TypeError):
        ok = False
    rastro("validar_nota: '%s' esta entre 1 e 5? %s" % (nota, "sim" if ok else "nao"))
    return ok


def validar_conteudo_zip(arquivo_ou_caminho):
    """RN03 (integridade binária): garante que o arquivo possui estrutura ZIP real (magic bytes PK) e não está corrompido."""
    if not arquivo_ou_caminho:
        return False
    if hasattr(arquivo_ou_caminho, "seek") and hasattr(arquivo_ou_caminho, "read"):
        pos = arquivo_ou_caminho.tell()
        arquivo_ou_caminho.seek(0)
        cabecalho = arquivo_ou_caminho.read(4)
        arquivo_ou_caminho.seek(0)
        ok = (cabecalho.startswith(b"PK\x03\x04") or cabecalho.startswith(b"PK\x05\x06")) and zipfile.is_zipfile(arquivo_ou_caminho)
        arquivo_ou_caminho.seek(pos)
        return bool(ok)
    return bool(zipfile.is_zipfile(arquivo_ou_caminho))


