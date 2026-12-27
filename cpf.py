def limpar_cpf(texto):
    return "".join(c for c in texto if c.isdigit())


def digito_verificador(numeros):
    peso_inicial = len(numeros) + 1
    soma = sum(int(n) * peso for n, peso in zip(numeros, range(peso_inicial, 1, -1)))
    resto = soma % 11
    return  "0" if resto < 2 else str(11 - resto)



def cpf_valido(cpf):
    if len(cpf) != 11 or not cpf.isdigit():
        return False
    if cpf == cpf[0] * 11:
        return False

    primeiro = digito_verificador(cpf[:9])
    segundo = digito_verificador(cpf[:9] + primeiro)
    return cpf[9:] == primeiro + segundo


def mascarar_cpf(cpf):
    return f"***.{cpf[3:6]}.{cpf[6:9]}-**"