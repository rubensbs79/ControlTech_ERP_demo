import io
import os
from datetime import date
from decimal import Decimal
from typing import Optional
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from app.core.config import settings


def numero_por_extenso(valor: Decimal) -> str:
    """Converte um número decimal para extenso em português"""
    valor_int = int(valor)
    valor_centavos = int((valor - valor_int) * 100)
    
    unidades = ['', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove']
    dezenas_especiais = ['dez', 'onze', 'doze', 'treze', 'quatorze', 'quinze', 'dezesseis', 'dezessete', 'dezoito', 'dezenove']
    dezenas = ['', '', 'vinte', 'trinta', 'quarenta', 'cinquenta', 'sessenta', 'setenta', 'oitenta', 'noventa']
    centenas = ['', 'cento', 'duzentos', 'trezentos', 'quatrocentos', 'quinhentos', 'seiscentos', 'setecentos', 'oitocentos', 'novecentos']
    
    def converter_tres_digitos(num):
        if num == 0:
            return ''
        if num == 100:
            return 'cem'
        
        texto = []
        c = num // 100
        d = (num % 100) // 10
        u = num % 10
        
        if c > 0:
            texto.append(centenas[c])
        
        if d == 1:
            texto.append(dezenas_especiais[u])
        else:
            if d > 1:
                texto.append(dezenas[d])
            if u > 0:
                texto.append(unidades[u])
        
        return ' e '.join(texto)
    
    def formatar_milhares(num):
        if num == 0:
            return 'zero'
        
        milhares = num // 1000
        resto = num % 1000
        
        partes = []
        
        if milhares > 0:
            if milhares == 1:
                partes.append('mil')
            else:
                partes.append(f"{converter_tres_digitos(milhares)} mil")
        
        if resto > 0:
            partes.append(converter_tres_digitos(resto))
        
        return ' e '.join(partes)
    
    texto_reais = formatar_milhares(valor_int)
    if valor_int == 1:
        texto_reais += ' real'
    else:
        texto_reais += ' reais'
    
    if valor_centavos > 0:
        texto_centavos = converter_tres_digitos(valor_centavos)
        if valor_centavos == 1:
            texto_centavos += ' centavo'
        else:
            texto_centavos += ' centavos'
        return f"{texto_reais} e {texto_centavos}"
    
    return texto_reais


def extrair_cidade_uf(endereco: str) -> str:
    """Extrai cidade e UF do endereço (formato aproximado)"""
    # Tenta extrair padrões comuns como "Cidade - UF" ou "Cidade/UF"
    if not endereco:
        return ""
    
    # Remove espaços extras
    endereco = ' '.join(endereco.split())
    
    # Tenta encontrar padrão de UF (2 letras no final após vírgula ou traço)
    import re
    # Padrão: vírgula ou traço seguido de 2-3 palavras e 2 letras maiúsculas
    match = re.search(r'[,]\s*([^,]+?)\s*[-]\s*([A-Z]{2})\s*$', endereco)
    if match:
        cidade = match.group(1).strip()
        uf = match.group(2).strip()
        return f"{cidade}/{uf}"
    
    # Padrão alternativo: cidade/UF
    match = re.search(r'([^,/]+)\s*[/]\s*([A-Z]{2})\s*$', endereco)
    if match:
        cidade = match.group(1).strip()
        uf = match.group(2).strip()
        return f"{cidade}/{uf}"
    
    # Se não encontrar, retorna apenas o último trecho do endereço
    partes = endereco.split(',')
    if len(partes) >= 2:
        return partes[-1].strip()
    
    return endereco.split(',')[-1].strip() if ',' in endereco else endereco.strip()


def gerar_recibo_contribuicao(
    nome_contribuinte: str,
    cpf_contribuinte: str,
    data_contribuicao: date,
    valor_contribuicao: Decimal,
    nome_empresa: str,
    cnpj_empresa: str,
    endereco_empresa: str,
    data_emissao: Optional[date] = None,
    logo_path: Optional[str] = None,
    referencia_contas_receber: Optional[str] = None,
) -> io.BytesIO:
    """
    Gera recibo de contribuição em PDF conforme modelo especificado
    
    Args:
        nome_contribuinte: Nome do usuário contribuinte
        cpf_contribuinte: CPF do contribuinte
        data_contribuicao: Data da contribuição
        valor_contribuicao: Valor da contribuição
        nome_empresa: Nome da empresa/entidade recebedora
        cnpj_empresa: CNPJ da empresa
        endereco_empresa: Endereço completo da empresa (para extrair cidade/UF)
        data_emissao: Data de emissão do recibo (padrão: data atual)
        logo_path: Caminho relativo da logomarca (ex: /api/uploads/logos/logo_xxx.jpg)
    
    Returns:
        BytesIO: Buffer com o PDF do recibo
    """
    if data_emissao is None:
        data_emissao = date.today()
    
    buffer = io.BytesIO()
    
    # Criar documento PDF
    doc = SimpleDocTemplate(buffer, pagesize=A4, 
                           leftMargin=2*cm, rightMargin=2*cm,
                           topMargin=2*cm, bottomMargin=2*cm)
    elements = []
    
    # Converter path relativo da logomarca para caminho físico (se fornecido)
    logo_fisico_path = None
    if logo_path:
        try:
            # Extrair nome do arquivo do path relativo (/api/uploads/logos/logo_xxx.jpg)
            safe_filename = os.path.basename(logo_path.replace('/api/uploads/logos/', '').replace('/api/uploads/', ''))
            # Construir caminho físico completo
            logo_dir = os.path.join(settings.UPLOAD_DIR, "logos")
            logo_fisico_path = os.path.join(logo_dir, safe_filename)
            # Verificar se o arquivo existe
            if not os.path.exists(logo_fisico_path) or not os.path.isfile(logo_fisico_path):
                logo_fisico_path = None
        except Exception as e:
            print(f"Aviso: Erro ao processar caminho da logomarca: {str(e)}")
            logo_fisico_path = None
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#000000'),
        spaceAfter=30,
        alignment=1,  # Centralizado
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#000000'),
        spaceAfter=12,
        alignment=4,  # Justificado
        leading=18
    )
    
    assinatura_style = ParagraphStyle(
        'CustomAssinatura',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#000000'),
        spaceAfter=6,
        alignment=1,  # Centralizado
        leading=18
    )
    
    # Logomarca no topo (se disponível)
    if logo_fisico_path:
        try:
            from PIL import Image as PILImage
            
            # Carregar imagem com PIL para obter dimensões
            pil_img = PILImage.open(logo_fisico_path)
            img_width, img_height = pil_img.size
            
            # Calcular dimensões máximas (largura máxima de 8cm, altura máxima de 4cm)
            max_width = 8 * cm
            max_height = 4 * cm
            
            # Calcular proporção para ajustar
            width_ratio = max_width / img_width
            height_ratio = max_height / img_height
            ratio = min(width_ratio, height_ratio)  # Usar o menor para manter proporção
            
            # Calcular novas dimensões
            new_width = img_width * ratio
            new_height = img_height * ratio
            
            # Criar imagem com dimensões calculadas
            logo_img = Image(logo_fisico_path, width=new_width, height=new_height)
            logo_img.hAlign = 'CENTER'  # Centralizar
            elements.append(logo_img)
            elements.append(Spacer(1, 0.5*cm))
        except ImportError:
            # Se PIL não estiver disponível, tentar sem cálculo de proporção
            try:
                logo_img = Image(logo_fisico_path, width=6*cm, height=3*cm)
                logo_img.hAlign = 'CENTER'
                elements.append(logo_img)
                elements.append(Spacer(1, 0.5*cm))
            except Exception as e:
                print(f"Aviso: Não foi possível carregar logomarca: {str(e)}")
        except Exception as e:
            # Se houver erro ao carregar imagem, apenas continua sem ela
            print(f"Aviso: Não foi possível carregar logomarca: {str(e)}")
    
    # Título
    elements.append(Paragraph("<b>RECIBO DE CONTRIBUIÇÃO</b>", title_style))
    elements.append(Spacer(1, 1*cm))
    
    # Texto do recibo
    valor_extenso = numero_por_extenso(valor_contribuicao)
    valor_formatado = f"R$ {valor_contribuicao:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    data_contrib_formatada = data_contribuicao.strftime('%d/%m/%Y')
    data_emissao_formatada = data_emissao.strftime('%d/%m/%Y')
    cidade_uf = extrair_cidade_uf(endereco_empresa)
    
    # Formatando CNPJ
    cnpj_formatado = cnpj_empresa
    if len(cnpj_empresa) == 14:
        cnpj_formatado = f"{cnpj_empresa[:2]}.{cnpj_empresa[2:5]}.{cnpj_empresa[5:8]}/{cnpj_empresa[8:12]}-{cnpj_empresa[12:]}"
    
    # Formatando CPF
    cpf_formatado = cpf_contribuinte
    if len(cpf_contribuinte) == 11:
        cpf_formatado = f"{cpf_contribuinte[:3]}.{cpf_contribuinte[3:6]}.{cpf_contribuinte[6:9]}-{cpf_contribuinte[9:]}"
    
    texto_recibo = f"""
    A <b>{nome_empresa}</b>, inscrita no CNPJ nº {cnpj_formatado}, declara que recebeu de 
    <b>{nome_contribuinte}</b>, inscrito no CPF nº {cpf_formatado}, a importância de 
    <b>{valor_formatado} ({valor_extenso})</b>, referente à contribuição realizada na data de {data_contrib_formatada}.
    <br/><br/>
    O presente recibo é emitido para fins de comprovação da contribuição efetuada.
    <br/><br/>
    Local e data: {cidade_uf}, {data_emissao_formatada}.
    """
    
    elements.append(Paragraph(texto_recibo, normal_style))
    if referencia_contas_receber and str(referencia_contas_receber).strip():
        ref = str(referencia_contas_receber).strip().replace("&", "&amp;").replace("<", "&lt;")
        elements.append(Spacer(1, 0.4 * cm))
        elements.append(
            Paragraph(
                f"<b>Referência — contas a receber:</b> {ref}",
                normal_style,
            )
        )
    elements.append(Spacer(1, 2*cm))
    
    # Informações da empresa
    elements.append(Paragraph(f"<b>{nome_empresa}</b>", assinatura_style))
    elements.append(Paragraph(f"CNPJ: {cnpj_formatado}", assinatura_style))
    
    # Gerar PDF
    doc.build(elements)
    buffer.seek(0)
    
    return buffer

