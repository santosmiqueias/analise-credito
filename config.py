import os 

class ConfiguracaoInvalida(RuntimeError):
    pass



def ler_obrigatoria(nome):
    valor = os.environ.get(nome, "").strip()
    if not valor:
        raise ConfiguracaoInvalida(f"Variável de ambiente obrigatória ausente: {nome}")
    return valor