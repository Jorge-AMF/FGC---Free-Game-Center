import pytest
from app import criar_app


@pytest.fixture
def app(tmp_path):
    """Cria instância isolada do FGC com banco e diretórios temporários."""
    return criar_app({"TESTING": True,
                      "BANCO": str(tmp_path / "teste.db"),
                      "UPLOADS": str(tmp_path / "uploads"),
                      "CAPAS": str(tmp_path / "capas"),
                      "BIBLIOTECA": str(tmp_path / "biblioteca")})


@pytest.fixture
def cliente(app):
    """Cria um FGC de teste com banco e pasta de uploads temporários (não mexe nos dados reais)."""
    return app.test_client()
