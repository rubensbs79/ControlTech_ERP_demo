import csv
import io
from datetime import date
from decimal import Decimal
from typing import List, Optional
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

# Tentar registrar fonte Arial (comum no Windows)
# Se não disponível, usar a fonte padrão
try:
    # Tentar registrar Arial
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    # Usar fonte padrão por enquanto
except:
    pass


def gerar_csv_livro_caixa(
    dados: dict,
    tipo: str = "analitico",
    empresa_nome: Optional[str] = None
) -> io.BytesIO:
    """Gera arquivo CSV do livro caixa"""
    output_str = io.StringIO()
    writer = csv.writer(output_str, delimiter=';', lineterminator='\n')
    
    # Cabeçalho
    writer.writerow(['LIVRO CAIXA'])
    if empresa_nome:
        writer.writerow(['Empresa:', empresa_nome])
    writer.writerow(['Período:', f"{dados.get('periodo_inicio')} a {dados.get('periodo_fim')}"])
    writer.writerow(['Tipo:', 'Analítico' if tipo == 'analitico' else 'Sintético'])
    writer.writerow([])
    
    # Resumo
    writer.writerow(['RESUMO'])
    saldo_inicial = float(dados.get('saldo_inicial', 0))
    total_entradas = float(dados.get('total_entradas', 0))
    total_saidas = float(dados.get('total_saidas', 0))
    saldo_final = float(dados.get('saldo_final', 0))
    
    writer.writerow(['Saldo Inicial', f"{saldo_inicial:.2f}".replace('.', ',')])
    writer.writerow(['Total Entradas', f"{total_entradas:.2f}".replace('.', ',')])
    writer.writerow(['Total Saídas', f"{total_saidas:.2f}".replace('.', ',')])
    writer.writerow(['Saldo Final', f"{saldo_final:.2f}".replace('.', ',')])
    writer.writerow([])
    
    # Movimentações
    writer.writerow(['MOVIMENTAÇÕES'])
    if tipo == 'analitico':
        writer.writerow(['Data', 'Tipo', 'Descrição', 'Documento', 'Categoria', 'Entrada', 'Saída', 'Saldo Diário'])
        for mov in dados.get('movimentacoes', []):
            writer.writerow([
                mov.get('data', ''),
                mov.get('tipo', '').upper(),
                mov.get('descricao', ''),
                mov.get('documento', ''),
                mov.get('categoria', ''),
                f"{mov.get('entrada') or 0:.2f}".replace('.', ',') if mov.get('entrada') else '',
                f"{mov.get('saida') or 0:.2f}".replace('.', ',') if mov.get('saida') else '',
                f"{mov.get('saldo_diario', 0):.2f}".replace('.', ',')
            ])
    else:
        writer.writerow(['Data', 'Total Entradas', 'Total Saídas', 'Qtd. Entradas', 'Qtd. Saídas', 'Saldo Diário'])
        for mov in dados.get('movimentacoes', []):
            writer.writerow([
                mov.get('data', ''),
                f"{mov.get('total_entradas', 0):.2f}".replace('.', ','),
                f"{mov.get('total_saidas', 0):.2f}".replace('.', ','),
                mov.get('quantidade_entradas', 0),
                mov.get('quantidade_saidas', 0),
                f"{mov.get('saldo_diario', 0):.2f}".replace('.', ',')
            ])
    
    # Fechamentos (se disponíveis)
    if dados.get('fechamento_diario'):
        writer.writerow([])
        writer.writerow(['FECHAMENTO DIÁRIO'])
        writer.writerow(['Data', 'Saldo Inicial', 'Total Entradas', 'Total Saídas', 'Saldo Final', 'Qtd. Movimentações'])
        for fechamento in dados['fechamento_diario']:
            writer.writerow([
                fechamento.get('data', ''),
                f"{fechamento.get('saldo_inicial', 0):.2f}".replace('.', ','),
                f"{fechamento.get('total_entradas', 0):.2f}".replace('.', ','),
                f"{fechamento.get('total_saidas', 0):.2f}".replace('.', ','),
                f"{fechamento.get('saldo_final', 0):.2f}".replace('.', ','),
                fechamento.get('quantidade_movimentacoes', 0)
            ])
    
    if dados.get('fechamento_mensal'):
        writer.writerow([])
        writer.writerow(['FECHAMENTO MENSAL'])
        writer.writerow(['Mês', 'Saldo Inicial', 'Total Entradas', 'Total Saídas', 'Saldo Final', 'Qtd. Movimentações'])
        for fechamento in dados['fechamento_mensal']:
            writer.writerow([
                fechamento.get('mes', ''),
                f"{fechamento.get('saldo_inicial', 0):.2f}".replace('.', ','),
                f"{fechamento.get('total_entradas', 0):.2f}".replace('.', ','),
                f"{fechamento.get('total_saidas', 0):.2f}".replace('.', ','),
                f"{fechamento.get('saldo_final', 0):.2f}".replace('.', ','),
                fechamento.get('quantidade_movimentacoes', 0)
            ])
    
    if dados.get('fechamento_anual'):
        writer.writerow([])
        writer.writerow(['FECHAMENTO ANUAL'])
        writer.writerow(['Ano', 'Saldo Inicial', 'Total Entradas', 'Total Saídas', 'Saldo Final', 'Qtd. Movimentações'])
        for fechamento in dados['fechamento_anual']:
            writer.writerow([
                fechamento.get('ano', ''),
                f"{fechamento.get('saldo_inicial', 0):.2f}".replace('.', ','),
                f"{fechamento.get('total_entradas', 0):.2f}".replace('.', ','),
                f"{fechamento.get('total_saidas', 0):.2f}".replace('.', ','),
                f"{fechamento.get('saldo_final', 0):.2f}".replace('.', ','),
                fechamento.get('quantidade_movimentacoes', 0)
            ])
    
    # Converter StringIO para BytesIO com encoding UTF-8 BOM para Excel
    content = output_str.getvalue()
    output_bytes = io.BytesIO()
    output_bytes.write('\ufeff'.encode('utf-8-sig'))  # BOM para UTF-8 no Excel
    output_bytes.write(content.encode('utf-8-sig'))
    output_bytes.seek(0)
    return output_bytes


def gerar_pdf_livro_caixa(
    dados: dict,
    tipo: str = "analitico",
    empresa_nome: Optional[str] = None
) -> io.BytesIO:
    """Gera arquivo PDF do livro caixa"""
    buffer = io.BytesIO()
    
    # Criar documento PDF
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1976D2'),
        spaceAfter=30,
        alignment=1  # Center
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#424242'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Título
    elements.append(Paragraph("LIVRO CAIXA", title_style))
    elements.append(Spacer(1, 0.5*cm))
    
    # Informações da empresa e período
    info_data = []
    if empresa_nome:
        info_data.append(['Empresa:', empresa_nome])
    info_data.append(['Período:', f"{dados['periodo_inicio']} a {dados['periodo_fim']}"])
    info_data.append(['Tipo:', 'Analítico' if tipo == 'analitico' else 'Sintético'])
    
    info_table = Table(info_data, colWidths=[4*cm, 15*cm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Resumo
    elements.append(Paragraph("RESUMO", heading_style))
    resumo_data = [
        ['Saldo Inicial', f"R$ {dados['saldo_inicial']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Total Entradas', f"R$ {dados['total_entradas']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Total Saídas', f"R$ {dados['total_saidas']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Saldo Final', f"R$ {dados['saldo_final']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
    ]
    
    resumo_table = Table(resumo_data, colWidths=[6*cm, 13*cm])
    resumo_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E3F2FD')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(resumo_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Movimentações
    elements.append(Paragraph("MOVIMENTAÇÕES", heading_style))
    
    if tipo == 'analitico':
        mov_data = [['Data', 'Tipo', 'Descrição', 'Entrada', 'Saída', 'Saldo']]
        
        for mov in dados.get('movimentacoes', [])[:50]:  # Limitar a 50 registros por página
            entrada_val = f"R$ {mov.get('entrada') or 0:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if mov.get('entrada') else '-'
            saida_val = f"R$ {mov.get('saida') or 0:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if mov.get('saida') else '-'
            saldo_val = f"R$ {mov.get('saldo_diario', 0):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            
            mov_data.append([
                str(mov.get('data', '')),
                mov.get('tipo', '').upper(),
                mov.get('descricao', '')[:40],  # Limitar tamanho
                entrada_val,
                saida_val,
                saldo_val
            ])
    else:
        mov_data = [['Data', 'Entradas', 'Saídas', 'Qtd. Ent.', 'Qtd. Saíd.', 'Saldo']]
        
        for mov in dados.get('movimentacoes', [])[:50]:
            mov_data.append([
                str(mov.get('data', '')),
                f"R$ {mov.get('total_entradas', 0):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"R$ {mov.get('total_saidas', 0):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                str(mov.get('quantidade_entradas', 0)),
                str(mov.get('quantidade_saidas', 0)),
                f"R$ {mov.get('saldo_diario', 0):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            ])
    
    if len(mov_data) > 1:
        mov_table = Table(mov_data, colWidths=[2.5*cm, 2*cm, 5*cm, 2.5*cm, 2.5*cm, 3.5*cm])
        mov_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ALIGN', (3, 1), (-1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FAFAFA')]),
        ]))
        elements.append(mov_table)
    
    # Construir PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


def gerar_csv_relatorio_contribuicoes(
    dados: dict,
    tipo: str = "analitico",
    agrupamento: str = "cronologico",
    empresa_nome: Optional[str] = None
) -> io.BytesIO:
    """Gera arquivo CSV do relatório de contribuições"""
    output_str = io.StringIO()
    writer = csv.writer(output_str, delimiter=';', lineterminator='\n')
    
    # Cabeçalho
    writer.writerow(['RELATÓRIO DE CONTRIBUIÇÕES'])
    if empresa_nome:
        writer.writerow(['Empresa:', empresa_nome])
    writer.writerow(['Período:', f"{dados.get('periodo_inicio')} a {dados.get('periodo_fim')}"])
    writer.writerow(['Tipo:', 'Analítico' if tipo == 'analitico' else 'Sintético'])
    
    agrupamento_pt = {
        'cronologico': 'Cronológico',
        'categoria': 'Por Categoria',
        'usuario': 'Por Usuário'
    }
    writer.writerow(['Agrupamento:', agrupamento_pt.get(agrupamento, agrupamento)])
    writer.writerow([])
    
    # Resumo
    writer.writerow(['RESUMO'])
    total = float(dados.get('total', 0))
    quantidade = int(dados.get('quantidade', 0))
    valor_medio = float(dados.get('valor_medio', 0))
    
    writer.writerow(['Total', f"{total:.2f}".replace('.', ',')])
    writer.writerow(['Quantidade', quantidade])
    writer.writerow(['Valor Médio', f"{valor_medio:.2f}".replace('.', ',')])
    
    if dados.get('total_por_status'):
        writer.writerow([])
        writer.writerow(['TOTAL POR STATUS'])
        for status, valor in dados['total_por_status'].items():
            writer.writerow([status, f"{float(valor):.2f}".replace('.', ',')])
    
    writer.writerow([])
    writer.writerow(['DADOS'])
    
    if tipo == 'analitico':
        # Relatório analítico
        writer.writerow(['Data', 'Usuário', 'Categoria', 'Valor', 'Status', 'Documento', 'Observações'])
        for contrib in dados.get('contribuicoes', []):
            writer.writerow([
                contrib.get('data', ''),
                contrib.get('usuario', ''),
                contrib.get('categoria', ''),
                f"{float(contrib.get('valor', 0)):.2f}".replace('.', ','),
                contrib.get('status', ''),
                contrib.get('documento', ''),
                contrib.get('observacoes', '') or ''
            ])
    else:
        # Relatório sintético
        if agrupamento == 'cronologico':
            writer.writerow(['Data', 'Total', 'Quantidade', 'Valor Médio'])
            for item in dados.get('dados', []):
                writer.writerow([
                    item.get('data', ''),
                    f"{float(item.get('total', 0)):.2f}".replace('.', ','),
                    int(item.get('quantidade', 0)),
                    f"{float(item.get('valor_medio', 0)):.2f}".replace('.', ',')
                ])
        elif agrupamento == 'categoria':
            writer.writerow(['Categoria', 'Total', 'Quantidade', 'Valor Médio', 'Percentual'])
            for item in dados.get('dados', []):
                writer.writerow([
                    item.get('categoria', ''),
                    f"{float(item.get('total', 0)):.2f}".replace('.', ','),
                    int(item.get('quantidade', 0)),
                    f"{float(item.get('valor_medio', 0)):.2f}".replace('.', ','),
                    f"{float(item.get('percentual', 0)):.2f}".replace('.', ',') + '%'
                ])
        elif agrupamento == 'usuario':
            writer.writerow(['Usuário', 'Total', 'Quantidade', 'Valor Médio', 'Percentual'])
            for item in dados.get('dados', []):
                writer.writerow([
                    item.get('usuario', ''),
                    f"{float(item.get('total', 0)):.2f}".replace('.', ','),
                    int(item.get('quantidade', 0)),
                    f"{float(item.get('valor_medio', 0)):.2f}".replace('.', ','),
                    f"{float(item.get('percentual', 0)):.2f}".replace('.', ',') + '%'
                ])
    
    # Converter para BytesIO com encoding UTF-8 BOM
    content = output_str.getvalue()
    output_bytes = io.BytesIO()
    output_bytes.write('\ufeff'.encode('utf-8-sig'))
    output_bytes.write(content.encode('utf-8-sig'))
    output_bytes.seek(0)
    return output_bytes


def gerar_pdf_relatorio_contribuicoes(
    dados: dict,
    tipo: str = "analitico",
    agrupamento: str = "cronologico",
    empresa_nome: Optional[str] = None
) -> io.BytesIO:
    """Gera arquivo PDF do relatório de contribuições"""
    buffer = io.BytesIO()
    
    # Criar documento PDF
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1976D2'),
        spaceAfter=30,
        alignment=1
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#424242'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Título
    elements.append(Paragraph("RELATÓRIO DE CONTRIBUIÇÕES", title_style))
    elements.append(Spacer(1, 0.5*cm))
    
    # Informações
    info_data = []
    if empresa_nome:
        info_data.append(['Empresa:', empresa_nome])
    info_data.append(['Período:', f"{dados.get('periodo_inicio')} a {dados.get('periodo_fim')}"])
    info_data.append(['Tipo:', 'Analítico' if tipo == 'analitico' else 'Sintético'])
    
    agrupamento_pt = {
        'cronologico': 'Cronológico',
        'categoria': 'Por Categoria',
        'usuario': 'Por Usuário'
    }
    info_data.append(['Agrupamento:', agrupamento_pt.get(agrupamento, agrupamento)])
    
    info_table = Table(info_data, colWidths=[4*cm, 15*cm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Resumo
    elements.append(Paragraph("RESUMO", heading_style))
    total = float(dados.get('total', 0))
    quantidade = int(dados.get('quantidade', 0))
    valor_medio = float(dados.get('valor_medio', 0))
    
    resumo_data = [
        ['Total', f"R$ {total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Quantidade', str(quantidade)],
        ['Valor Médio', f"R$ {valor_medio:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
    ]
    
    if dados.get('total_por_status'):
        for status, valor in dados['total_por_status'].items():
            resumo_data.append([f'Total {status}', f"R$ {float(valor):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')])
    
    resumo_table = Table(resumo_data, colWidths=[6*cm, 13*cm])
    resumo_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E3F2FD')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(resumo_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Dados
    elements.append(Paragraph("DADOS", heading_style))
    
    if tipo == 'analitico':
        dados_table = [['Data', 'Usuário', 'Categoria', 'Valor', 'Status']]
        
        for contrib in dados.get('contribuicoes', [])[:100]:  # Limitar
            dados_table.append([
                str(contrib.get('data', '')),
                contrib.get('usuario', '')[:30],
                contrib.get('categoria', '')[:25],
                f"R$ {float(contrib.get('valor', 0)):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                contrib.get('status', '')
            ])
    else:
        if agrupamento == 'cronologico':
            dados_table = [['Data', 'Total', 'Quantidade', 'Valor Médio']]
            for item in dados.get('dados', []):
                dados_table.append([
                    str(item.get('data', '')),
                    f"R$ {float(item.get('total', 0)):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    str(item.get('quantidade', 0)),
                    f"R$ {float(item.get('valor_medio', 0)):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                ])
        elif agrupamento == 'categoria':
            dados_table = [['Categoria', 'Total', 'Qtd.', 'Valor Médio', '%']]
            for item in dados.get('dados', []):
                dados_table.append([
                    item.get('categoria', '')[:30],
                    f"R$ {float(item.get('total', 0)):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    str(item.get('quantidade', 0)),
                    f"R$ {float(item.get('valor_medio', 0)):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    f"{float(item.get('percentual', 0)):.2f}%".replace('.', ',')
                ])
        elif agrupamento == 'usuario':
            dados_table = [['Usuário', 'Total', 'Qtd.', 'Valor Médio', '%']]
            for item in dados.get('dados', []):
                dados_table.append([
                    item.get('usuario', '')[:30],
                    f"R$ {float(item.get('total', 0)):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    str(item.get('quantidade', 0)),
                    f"R$ {float(item.get('valor_medio', 0)):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    f"{float(item.get('percentual', 0)):.2f}%".replace('.', ',')
                ])
    
    if len(dados_table) > 1:
        col_widths = {
            'analitico': [3*cm, 4*cm, 3.5*cm, 3*cm, 2.5*cm],
            'cronologico': [3*cm, 4*cm, 3*cm, 4*cm],
            'categoria': [4*cm, 3.5*cm, 2.5*cm, 3*cm, 3*cm],
            'usuario': [4*cm, 3.5*cm, 2.5*cm, 3*cm, 3*cm],
        }
        
        width_key = tipo if tipo == 'analitico' else agrupamento
        widths = col_widths.get(width_key, [3*cm] * (len(dados_table[0]) if dados_table else 1))
        
        table = Table(dados_table, colWidths=widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ALIGN', (-3, 1), (-1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FAFAFA')]),
        ]))
        elements.append(table)
    
    # Construir PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


def gerar_csv_relatorio_despesas(
    dados: dict,
    tipo: str = "analitico",
    agrupamento: str = "cronologico",
    empresa_nome: Optional[str] = None
) -> io.BytesIO:
    """Gera arquivo CSV do relatório de despesas"""
    output_str = io.StringIO()
    writer = csv.writer(output_str, delimiter=';', lineterminator='\n')
    
    # Cabeçalho
    writer.writerow(['RELATÓRIO DE DESPESAS'])
    if empresa_nome:
        writer.writerow(['Empresa:', empresa_nome])
    writer.writerow(['Período:', f"{dados.get('periodo_inicio', '')} a {dados.get('periodo_fim', '')}"])
    writer.writerow(['Tipo:', 'Analítico'])
    
    agrupamento_pt = {
        'cronologico': 'Cronológico',
        'tipo': 'Por Tipo',
        'usuario': 'Por Usuário'
    }
    writer.writerow(['Agrupamento:', agrupamento_pt.get(agrupamento, agrupamento)])
    writer.writerow([])
    
    # Resumo
    writer.writerow(['RESUMO'])
    total = float(dados.get('total', 0))
    quantidade = int(dados.get('quantidade', 0))
    valor_medio = float(dados.get('valor_medio', 0))
    
    writer.writerow(['Total', f"{total:.2f}".replace('.', ',')])
    writer.writerow(['Quantidade', quantidade])
    writer.writerow(['Valor Médio', f"{valor_medio:.2f}".replace('.', ',')])
    
    writer.writerow([])
    writer.writerow(['DADOS'])
    
    # Relatório analítico
    writer.writerow(['Data', 'Tipo', 'Valor', 'Lançado Por', 'Descrição', 'Documento'])
    for despesa in dados.get('despesas', []):
        writer.writerow([
            despesa.get('data', ''),
            despesa.get('tipo', ''),
            f"{float(despesa.get('valor', 0)):.2f}".replace('.', ','),
            despesa.get('lancado_por', '') or '',
            despesa.get('descricao', '') or '',
            despesa.get('documento', '') or ''
        ])
    
    # Converter para BytesIO com encoding UTF-8 BOM
    content = output_str.getvalue()
    output_bytes = io.BytesIO()
    output_bytes.write('\ufeff'.encode('utf-8-sig'))
    output_bytes.write(content.encode('utf-8-sig'))
    output_bytes.seek(0)
    return output_bytes


def gerar_pdf_relatorio_despesas(
    dados: dict,
    tipo: str = "analitico",
    agrupamento: str = "cronologico",
    empresa_nome: Optional[str] = None
) -> io.BytesIO:
    """Gera arquivo PDF do relatório de despesas"""
    buffer = io.BytesIO()
    
    # Criar documento PDF
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#D32F2F'),
        spaceAfter=30,
        alignment=1
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#424242'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Título
    elements.append(Paragraph("RELATÓRIO DE DESPESAS", title_style))
    elements.append(Spacer(1, 0.5*cm))
    
    # Informações
    info_data = []
    if empresa_nome:
        info_data.append(['Empresa:', empresa_nome])
    info_data.append(['Período:', f"{dados.get('periodo_inicio', '')} a {dados.get('periodo_fim', '')}"])
    info_data.append(['Tipo:', 'Analítico'])
    
    agrupamento_pt = {
        'cronologico': 'Cronológico',
        'tipo': 'Por Tipo',
        'usuario': 'Por Usuário'
    }
    info_data.append(['Agrupamento:', agrupamento_pt.get(agrupamento, agrupamento)])
    
    info_table = Table(info_data, colWidths=[4*cm, 15*cm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Resumo
    elements.append(Paragraph("RESUMO", heading_style))
    total = float(dados.get('total', 0))
    quantidade = int(dados.get('quantidade', 0))
    valor_medio = float(dados.get('valor_medio', 0))
    
    resumo_data = [
        ['Total', f"R$ {total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Quantidade', str(quantidade)],
        ['Valor Médio', f"R$ {valor_medio:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
    ]
    
    resumo_table = Table(resumo_data, colWidths=[6*cm, 13*cm])
    resumo_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#FFEBEE')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(resumo_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Dados
    elements.append(Paragraph("DADOS", heading_style))
    
    dados_table = [['Data', 'Tipo', 'Valor', 'Lançado Por', 'Descrição']]
    
    for despesa in dados.get('despesas', [])[:100]:  # Limitar
        dados_table.append([
            str(despesa.get('data', '')),
            despesa.get('tipo', '')[:30],
            f"R$ {float(despesa.get('valor', 0)):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            (despesa.get('lancado_por', '') or '')[:25],
            (despesa.get('descricao', '') or '')[:30]
        ])
    
    if len(dados_table) > 1:
        table = Table(dados_table, colWidths=[3*cm, 4*cm, 3*cm, 3.5*cm, 3.5*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D32F2F')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ALIGN', (2, 1), (2, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FAFAFA')]),
        ]))
        elements.append(table)
    
    # Construir PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


def gerar_csv_aniversariantes(
    dados: dict,
    empresa_nome: Optional[str] = None,
    incluir_email: bool = True,
    incluir_telefone: bool = True
) -> io.BytesIO:
    """Gera arquivo CSV do relatório de aniversariantes"""
    output_str = io.StringIO()
    writer = csv.writer(output_str, delimiter=';', lineterminator='\n')
    
    # Cabeçalho
    writer.writerow(['RELATÓRIO DE ANIVERSARIANTES'])
    if empresa_nome:
        writer.writerow(['Empresa:', empresa_nome])
    writer.writerow(['Mês/Ano:', f"{dados.get('mes_nome')}/{dados.get('ano')}"])
    writer.writerow(['Total de Aniversariantes:', dados.get('total_aniversariantes', 0)])
    writer.writerow([])
    
    # Cabeçalho da tabela
    headers = ['Nome', 'Data Aniversário', 'Idade a Completar', 'Classe']
    if incluir_email:
        headers.append('Email')
    if incluir_telefone:
        headers.append('Telefone')
    writer.writerow(headers)
    
    # Dados
    for item in dados.get('aniversariantes', []):
        data_nasc = item.get('data_nascimento', '')
        if isinstance(data_nasc, str):
            # Formatar como DD/MM
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(data_nasc)
                data_formatada = f"{dt.day:02d}/{dt.month:02d}"
            except:
                data_formatada = data_nasc
        else:
            data_formatada = f"{data_nasc.day:02d}/{data_nasc.month:02d}"
        
        row = [
            item.get('nome', ''),
            data_formatada,
            item.get('idade_completar', 0),
            item.get('classe_nome', '') or ''
        ]
        if incluir_email:
            row.append(item.get('email', ''))
        if incluir_telefone:
            row.append(item.get('telefone', ''))
        writer.writerow(row)
    
    # Converter para BytesIO
    output_bytes = io.BytesIO()
    output_bytes.write(output_str.getvalue().encode('utf-8-sig'))
    output_bytes.seek(0)
    return output_bytes


def gerar_pdf_aniversariantes(
    dados: dict,
    empresa_nome: Optional[str] = None,
    incluir_email: bool = True,
    incluir_telefone: bool = True
) -> io.BytesIO:
    """Gera arquivo PDF do relatório de aniversariantes"""
    buffer = io.BytesIO()
    
    # Criar documento PDF
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1976D2'),
        spaceAfter=30,
        alignment=1
    )
    
    # Título
    elements.append(Paragraph("RELATÓRIO DE ANIVERSARIANTES", title_style))
    elements.append(Spacer(1, 0.5*cm))
    
    # Informações
    info_data = []
    if empresa_nome:
        info_data.append(['Empresa:', empresa_nome])
    info_data.append(['Mês/Ano:', f"{dados.get('mes_nome')}/{dados.get('ano')}"])
    info_data.append(['Total de Aniversariantes:', str(dados.get('total_aniversariantes', 0))])
    
    info_table = Table(info_data, colWidths=[4*cm, 15*cm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Tabela de aniversariantes
    if dados.get('aniversariantes'):
        table_data = []
        
        # Cabeçalho
        headers = ['Nome', 'Data Aniversário', 'Idade', 'Classe']
        if incluir_email:
            headers.append('Email')
        if incluir_telefone:
            headers.append('Telefone')
        table_data.append(headers)
        
        # Dados
        for item in dados.get('aniversariantes', []):
            data_nasc = item.get('data_nascimento', '')
            if isinstance(data_nasc, str):
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(data_nasc)
                    data_formatada = f"{dt.day:02d}/{dt.month:02d}"
                except:
                    data_formatada = data_nasc
            else:
                data_formatada = f"{data_nasc.day:02d}/{data_nasc.month:02d}"
            
            row = [
                item.get('nome', ''),
                data_formatada,
                str(item.get('idade_completar', 0)),
                item.get('classe_nome', '') or '-'
            ]
            if incluir_email:
                row.append(item.get('email', ''))
            if incluir_telefone:
                row.append(item.get('telefone', ''))
            table_data.append(row)
        
        # Calcular larguras das colunas
        col_widths = [5*cm, 3*cm, 2*cm, 4*cm]
        if incluir_email:
            col_widths.append(4*cm)
        if incluir_telefone:
            col_widths.append(3*cm)
        
        table = Table(table_data, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FAFAFA')]),
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph("Nenhum aniversariante encontrado para o mês selecionado.", styles['Normal']))
    
    # Construir PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer
