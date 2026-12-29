import pytest

from config import ConfiguracaoInvalida, ler_obrigatoria


def test_le_a_variavel_que_existe(monkeypatch):
    monkeypatch.setenv("VARIAVEL_DE_TESTE", "valor")

    assert ler_obrigatoria("VARIAVEL_DE_TESTE") == "valor"


def test_falha_quando_a_variavel_nao_existe(monkeypatch):
    monkeypatch.delenv("VARIAVEL_DE_TESTE", raising=False)

    with pytest.raises(ConfiguracaoInvalida, match="VARIAVEL_DE_TESTE"):
        ler_obrigatoria("VARIAVEL_DE_TESTE")


@pytest.mark.parametrize("valor", ["", "   "])
def test_falha_quando_a_variavel_esta_vazia(monkeypatch, valor):
    monkeypatch.setenv("VARIAVEL_DE_TESTE", valor)

    with pytest.raises(ConfiguracaoInvalida):
        ler_obrigatoria("VARIAVEL_DE_TESTE")