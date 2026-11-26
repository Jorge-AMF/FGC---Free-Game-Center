import os
import sys
import pytest

PASTA_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_FGC = os.path.join(PASTA_RAIZ, "FGC")
if PASTA_FGC not in sys.path:
    sys.path.insert(0, PASTA_FGC)

from app import criar_app


@pytest.fixture
def app(tmp_path):
    """Instância isolada da aplicação Flask com banco e diretórios temporários."""
    return criar_app({
        "TESTING": True,
        "BANCO": str(tmp_path / "teste.db"),
        "UPLOADS": str(tmp_path / "uploads"),
        "CAPAS": str(tmp_path / "capas"),
        "BIBLIOTECA": str(tmp_path / "biblioteca"),
    })


@pytest.fixture
def cliente(app):
    """Cliente de testes HTTP do Flask."""
    return app.test_client()

