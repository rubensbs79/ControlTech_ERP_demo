import re


def validar_cpf(cpf: str) -> bool:
    """
    Valida CPF (11 dígitos).
    Retorna True se o CPF for válido.
    """
    # Remove caracteres não numéricos
    cpf_numeros = re.sub(r'\D', '', cpf)
    
    # Deve ter 11 dígitos
    if len(cpf_numeros) != 11:
        return False
    
    # Verifica se todos os dígitos são iguais
    if cpf_numeros == cpf_numeros[0] * 11:
        return False
    
    # Validação dos dígitos verificadores
    def calcular_digito(cpf: str, multiplicadores: list) -> int:
        # Garantir que o tamanho do CPF corresponde ao tamanho dos multiplicadores
        if len(cpf) != len(multiplicadores):
            return -1
        soma = sum(int(cpf[i]) * multiplicadores[i] for i in range(len(multiplicadores)))
        resto = soma % 11
        return 0 if resto < 2 else 11 - resto
    
    # Calcula primeiro dígito verificador (usa 9 dígitos e 9 multiplicadores: 10 até 2)
    multiplicadores1 = list(range(10, 1, -1))  # [10, 9, 8, 7, 6, 5, 4, 3, 2]
    digito1 = calcular_digito(cpf_numeros[:9], multiplicadores1)
    
    if digito1 == -1 or int(cpf_numeros[9]) != digito1:
        return False
    
    # Calcula segundo dígito verificador (usa 10 dígitos e 10 multiplicadores: 11 até 2)
    multiplicadores2 = list(range(11, 1, -1))  # [11, 10, 9, 8, 7, 6, 5, 4, 3, 2]
    digito2 = calcular_digito(cpf_numeros[:10], multiplicadores2)
    
    if digito2 == -1 or int(cpf_numeros[10]) != digito2:
        return False
    
    return True


def validar_cnpj(cnpj: str) -> bool:
    """
    Valida CNPJ (14 dígitos).
    Retorna True se o CNPJ for válido.
    """
    # Remove caracteres não numéricos
    cnpj_numeros = re.sub(r'\D', '', cnpj)
    
    # Deve ter 14 dígitos
    if len(cnpj_numeros) != 14:
        return False
    
    # Verifica se todos os dígitos são iguais
    if cnpj_numeros == cnpj_numeros[0] * 14:
        return False
    
    # Validação dos dígitos verificadores
    def calcular_digito(cnpj: str, multiplicadores: list) -> int:
        # Garantir que o tamanho do CNPJ corresponde ao tamanho dos multiplicadores
        if len(cnpj) != len(multiplicadores):
            return -1
        soma = sum(int(cnpj[i]) * multiplicadores[i] for i in range(len(multiplicadores)))
        resto = soma % 11
        return 0 if resto < 2 else 11 - resto
    
    # Calcula primeiro dígito verificador (usa 12 dígitos e 12 multiplicadores)
    multiplicadores1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    digito1 = calcular_digito(cnpj_numeros[:12], multiplicadores1)
    
    if digito1 == -1 or int(cnpj_numeros[12]) != digito1:
        return False
    
    # Calcula segundo dígito verificador (usa 13 dígitos e 13 multiplicadores)
    multiplicadores2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    digito2 = calcular_digito(cnpj_numeros[:13], multiplicadores2)
    
    if digito2 == -1 or int(cnpj_numeros[13]) != digito2:
        return False
    
    return True


def validar_cpf_cnpj(documento: str) -> tuple[bool, str]:
    """
    Valida CPF ou CNPJ.
    Retorna (True/False, 'cpf'/'cnpj'/'invalido').
    """
    documento_numeros = re.sub(r'\D', '', documento)
    
    if len(documento_numeros) == 11:
        if validar_cpf(documento_numeros):
            return True, "cpf"
        return False, "invalido"
    elif len(documento_numeros) == 14:
        if validar_cnpj(documento_numeros):
            return True, "cnpj"
        return False, "invalido"
    else:
        return False, "invalido"

