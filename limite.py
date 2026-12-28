from fastapi import HTTPException

LIMITE_DE_PEDIDOS = 5
JANELA_EM_SEGUNDOS = 60


def verificar_limite(redis, ip):
    chave = f"limite:{ip}"

    redis.set(chave, 0, ex=JANELA_EM_SEGUNDOS, nx=True)
    pedidos = redis.incr(chave)

    if pedidos > LIMITE_DE_PEDIDOS:
        espera = redis.ttl(chave)
        raise HTTPException(
            status_code=429,
            detail="Muitos pedidos. Tente de novo daqui a pouco.",
            headers={"Retry-After": str(espera)},
        )