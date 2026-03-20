import io
import os
from datetime import date
from decimal import Decimal
from typing import Any, Dict, Optional
from xml.sax.saxutils import escape

from sqlalchemy.orm import Session, joinedload

from app.models.conta_receber import ContaReceber
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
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


def _fmt_moeda_recibo(val: Decimal) -> str:
    v = Decimal(val or 0)
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _situacao_recibo_label(sig: str) -> str:
    s = (sig or "").strip()
    if s == "Liquidada":
        return "Liquidada"
    mapping = {"parcial": "Parcial", "pendente": "Pendente", "vencido": "Vencido"}
    return mapping.get(s, s[:1].upper() + s[1:] if s else "—")


def montar_referencia_tabela_conta_receber(
    db: Session,
    conta_id: int,
    data_pagamento_conciliacao: date,
) -> Optional[Dict[str, Any]]:
    """
    Monta os dados da seção Referência do recibo (parcela vinculada à conciliação).

    Exemplo de apresentação no PDF:
        Referência :
        | Documento | Campanha | Grupo | Parcela | Vencimento | Final | Aberto | Data do pagamento | Situação |
        | DOC-...   | Nome camp.| B3A... | 1/1     | dd/mm/aaaa | R$ .. | R$ 0,00| dd/mm/aaaa        | Liquidada |
        Baixa registrada na conciliação.
    """
    from app.services.conta_receber_finance_service import compute_situacao_conta

    conta = (
        db.query(ContaReceber)
        .options(joinedload(ContaReceber.campanha_evento))
        .filter(ContaReceber.id == conta_id)
        .first()
    )
    if not conta:
        return None

    campanha = "—"
    if conta.campanha_evento is not None and getattr(conta.campanha_evento, "nome", None):
        campanha = str(conta.campanha_evento.nome)

    vf = Decimal(conta.valor_final if conta.valor_final is not None else conta.valor_original or 0)
    va = Decimal(conta.valor_aberto if conta.valor_aberto is not None else 0)
    sig = compute_situacao_conta(conta)

    venc = conta.data_vencimento.strftime("%d/%m/%Y") if conta.data_vencimento else "—"
    dpg = data_pagamento_conciliacao.strftime("%d/%m/%Y") if data_pagamento_conciliacao else "—"
    parcela_txt = f"{conta.parcela_numero}/{conta.total_parcelas}"

    return {
        "documento": str(conta.documento_numero or ""),
        "campanha": campanha,
        "grupo": str(conta.parcelamento_grupo_id or ""),
        "parcela": parcela_txt,
        "vencimento": venc,
        "final": _fmt_moeda_recibo(vf),
        "aberto": _fmt_moeda_recibo(va),
        "data_pagamento": dpg,
        "situacao": _situacao_recibo_label(sig),
    }


def email_html_referencia_tabela_ar(d: Dict[str, Any]) -> str:
    """HTML para corpo do e-mail (mesma estrutura conceitual do PDF)."""
    def td(x: Any) -> str:
        return escape(str(x if x is not None else "—"))

    return f"""
    <p><strong>Referência:</strong></p>
    <table border="1" cellpadding="5" cellspacing="0" style="border-collapse:collapse;font-size:12px;width:100%;max-width:640px;">
      <thead>
        <tr style="background:#e0e0e0;">
          <th>Documento</th><th>Campanha</th><th>Grupo</th><th>Parcela</th>
          <th>Vencimento</th><th>Final</th><th>Aberto</th><th>Data do pagamento</th><th>Situação</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>{td(d.get('documento'))}</td>
          <td>{td(d.get('campanha'))}</td>
          <td>{td(d.get('grupo'))}</td>
          <td>{td(d.get('parcela'))}</td>
          <td>{td(d.get('vencimento'))}</td>
          <td>{td(d.get('final'))}</td>
          <td>{td(d.get('aberto'))}</td>
          <td>{td(d.get('data_pagamento'))}</td>
          <td>{td(d.get('situacao'))}</td>
        </tr>
      </tbody>
    </table>
    <p>Baixa registrada na conciliação.</p>
    """


def email_texto_referencia_tabela_ar(d: Dict[str, Any]) -> str:
    """Texto plano para e-mail."""
    lines = [
        "Referência:",
        f"Documento: {d.get('documento', '—')}",
        f"Campanha: {d.get('campanha', '—')}",
        f"Grupo: {d.get('grupo', '—')}",
        f"Parcela: {d.get('parcela', '—')}",
        f"Vencimento: {d.get('vencimento', '—')}",
        f"Final: {d.get('final', '—')}",
        f"Aberto: {d.get('aberto', '—')}",
        f"Data do pagamento: {d.get('data_pagamento', '—')}",
        f"Situação: {d.get('situacao', '—')}",
        "",
        "Baixa registrada na conciliação.",
    ]
    return "\n".join(lines)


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
    referencia_tabela_ar: Optional[Dict[str, Any]] = None,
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
    if referencia_tabela_ar:
        ref_cell = ParagraphStyle(
            "RefCell",
            parent=normal_style,
            fontSize=7,
            leading=9,
            textColor=colors.HexColor("#000000"),
        )
        ref_hdr = ParagraphStyle(
            "RefHdr",
            parent=normal_style,
            fontName="Helvetica-Bold",
            fontSize=7,
            leading=9,
        )

        def _cell(x: Any) -> Paragraph:
            return Paragraph(escape(str(x if x is not None else "—")), ref_cell)

        def _hdr(x: str) -> Paragraph:
            return Paragraph(escape(x), ref_hdr)

        d = referencia_tabela_ar
        hdr = [
            _hdr("Documento"),
            _hdr("Campanha"),
            _hdr("Grupo"),
            _hdr("Parcela"),
            _hdr("Vencimento"),
            _hdr("Final"),
            _hdr("Aberto"),
            _hdr("Data do pagamento"),
            _hdr("Situação"),
        ]
        row = [
            _cell(d.get("documento")),
            _cell(d.get("campanha")),
            _cell(d.get("grupo")),
            _cell(d.get("parcela")),
            _cell(d.get("vencimento")),
            _cell(d.get("final")),
            _cell(d.get("aberto")),
            _cell(d.get("data_pagamento")),
            _cell(d.get("situacao")),
        ]
        data_tbl = [hdr, row]
        # Largura útil ~ largura A4 menos margens (16 cm); frações somam 1.0
        w = 16 * cm
        col_fracs = [0.12, 0.20, 0.10, 0.07, 0.10, 0.10, 0.10, 0.11, 0.10]
        col_w = [w * f for f in col_fracs]
        tbl = Table(data_tbl, colWidths=col_w, repeatRows=1)
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E0E0E0")),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 7),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 2),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        elements.append(Spacer(1, 0.5 * cm))
        elements.append(Paragraph("<b>Referência:</b>", normal_style))
        elements.append(Spacer(1, 0.2 * cm))
        elements.append(tbl)
        elements.append(Spacer(1, 0.4 * cm))
        elements.append(
            Paragraph("<b>Baixa registrada na conciliação.</b>", normal_style)
        )
    elif referencia_contas_receber and str(referencia_contas_receber).strip():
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

