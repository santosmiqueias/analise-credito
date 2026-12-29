def montar_mensagem(evento):
    valor = evento["valor_solicitado"]

    if evento["decisao"] == "APROVADO":
        return (
            f"Boa notícia! Seu crédito de R$ {valor} foi aprovado "
            f"em {evento['parcelas']}x de R$ {evento['valor_parcela']}."
        )
    if evento["decisao"] == "EM_ANALISE":
        return f"Recebemos seu pedido de R$ {valor}. Ele está em análise e logo daremos uma resposta."

    motivos = "; ".join(evento["motivos"])
    return f"Seu pedido de R$ {valor} não foi aprovado desta vez. Motivo: {motivos}."