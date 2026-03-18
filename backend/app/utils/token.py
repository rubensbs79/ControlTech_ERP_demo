import secrets


def gerar_token_seguro(tamanho: int = 32) -> str:
    """
    Gera um token seguro aleatório usando secrets.token_urlsafe.
    Retorna uma string URL-safe.
    """
    return secrets.token_urlsafe(tamanho)

