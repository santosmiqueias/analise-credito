import pytest

from cpf import cpf_valido, limpar_cpf, mascarar_cpf


def test_limpar_cpf():
    assert limpar_cpf("123.456.789-09") == "12345678909"


@pytest.mark.parametrize("cpf", ["12345678909", "11144477735"])
def test_cpf_valido(cpf):
    assert cpf_valido(cpf)


@pytest.mark.parametrize(
    "cpf",
    [
        "12345678900",   # dígitos verificadores errados
        "11111111111",   # todos os números iguais
        "1234567890",    # só 10 números
        "abcdefghijk",   # letras
    ],
)
def test_cpf_invalido(cpf):
    assert not cpf_valido(cpf)


def test_mascarar_cpf():
    assert mascarar_cpf("12345678909") == "***.456.789-**"