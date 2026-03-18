"""
Utilitários para campanhas/eventos
"""
from typing import Optional, List, Any
import json


def normalizar_categoria_ids(categoria_field: Any) -> Optional[List[int]]:
    """
    Normaliza o campo JSON categoria para uma lista de inteiros.
    Trata diferentes formatos retornados pelo MySQL/SQLAlchemy:
    - Lista de inteiros: [1, 2, 3]
    - Lista de strings: ["1", "2", "3"]
    - String JSON: "[1, 2, 3]"
    - None ou lista vazia: None
    - Lista com None: filtra None
    
    Args:
        categoria_field: Campo categoria da campanha (pode ser None, lista, string JSON)
        
    Returns:
        Lista de inteiros ou None se vazio/inválido
    """
    if categoria_field is None:
        return None
    
    # Se for string, tentar fazer parse JSON
    if isinstance(categoria_field, str):
        try:
            categoria_field = json.loads(categoria_field)
        except (json.JSONDecodeError, TypeError):
            return None
    
    # Se não for lista, retornar None
    if not isinstance(categoria_field, list):
        return None
    
    # Se lista vazia, retornar None
    if len(categoria_field) == 0:
        return None
    
    # Converter todos os elementos para inteiros, filtrando None e valores inválidos
    ids = []
    for item in categoria_field:
        if item is None:
            continue
        try:
            # Tentar converter para int
            id_int = int(item)
            ids.append(id_int)
        except (ValueError, TypeError):
            # Se falhar, ignorar o item
            continue
    
    # Retornar None se lista vazia após filtros
    return ids if len(ids) > 0 else None



