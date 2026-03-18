import re
import unicodedata


def gerar_slug(texto: str) -> str:
    """
    Gera um slug a partir de um texto.
    Exemplo: "Minha Campanha 2024" -> "minha-campanha-2024"
    """
    if not texto:
        return ""
    
    # Normalizar unicode (remover acentos)
    texto = unicodedata.normalize('NFKD', texto)
    texto = texto.encode('ASCII', 'ignore').decode('ASCII')
    
    # Converter para minúsculas
    texto = texto.lower()
    
    # Substituir espaços e caracteres especiais por hífen
    texto = re.sub(r'[^\w\s-]', '', texto)
    texto = re.sub(r'[-\s]+', '-', texto)
    
    # Remover hífens no início e fim
    texto = texto.strip('-')
    
    return texto

