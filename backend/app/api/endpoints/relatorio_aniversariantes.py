from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import extract, and_, or_
from datetime import date, datetime
import io
import csv
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.usuario import Usuario
from app.models.sindicato import Sindicato
from app.schemas.relatorio_aniversariantes import RelatorioAniversariantes, AniversarianteItem
from app.services.export_service import gerar_csv_aniversariantes, gerar_pdf_aniversariantes

router = APIRouter()

# Nomes dos meses em português
MESES = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
}


def calcular_idade_completar(data_nascimento: date, mes: int, ano: int) -> int:
    """Calcula a idade que será completada no mês/ano especificado"""
    if not data_nascimento:
        return 0
    
    # Ano de nascimento
    ano_nascimento = data_nascimento.year
    
    # Idade que será completada no mês selecionado
    # Como estamos filtrando apenas pelo mês de aniversário,
    # a idade será completada no mês/ano especificado
    idade = ano - ano_nascimento
    
    return max(0, idade)


@router.get("", response_model=RelatorioAniversariantes)
def obter_relatorio_aniversariantes(
    mes: int = Query(..., ge=1, le=12, description="Mês (1-12)"),
    ano: Optional[int] = Query(None, description="Ano (se não informado, usa ano atual)"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    apenas_ativos: bool = Query(True, description="Filtrar apenas usuários ativos"),
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes (lista de IDs)"),
    ordenacao: str = Query("data", description="Ordenação: 'nome' ou 'data'"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter relatório de aniversariantes do mês"""
    
    # Usar ano atual se não informado
    if ano is None:
        ano = datetime.now().year
    
    # Verificar permissões e filtrar por empresa
    tipo = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
    is_master = (
        getattr(current_user, 'is_master', False) or 
        tipo == "master"
    )
    
    # Query base
    query = db.query(Usuario).options(joinedload(Usuario.classe))
    
    # Filtrar por empresa
    if is_master:
        if empresa_id is not None:
            query = query.filter(Usuario.empresa_id == empresa_id)
    else:
        # Admin/gerente vê apenas usuários de sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Usuario.empresa_id == empresa_id_user)
        else:
            # Se não tiver empresa_id, não mostra nenhum usuário (segurança)
            query = query.filter(Usuario.id == None)
    
    # Filtrar apenas usuários ativos
    if apenas_ativos:
        query = query.filter(Usuario.ativo == True)
    
    # Filtrar por classes
    if classe_ids and len(classe_ids) > 0:
        query = query.filter(Usuario.classe_id.in_(classe_ids))
    
    # Filtrar por mês de aniversário (usuários com data_nascimento)
    query = query.filter(
        and_(
            Usuario.data_nascimento.isnot(None),
            extract('month', Usuario.data_nascimento) == mes
        )
    )
    
    # Buscar usuários
    usuarios = query.all()
    
    # Processar e calcular idade
    aniversariantes = []
    for usuario in usuarios:
        if usuario.data_nascimento:
            idade = calcular_idade_completar(usuario.data_nascimento, mes, ano)
            aniversariantes.append({
                'id': usuario.id,
                'nome': usuario.nome,
                'data_nascimento': usuario.data_nascimento,
                'dia_aniversario': usuario.data_nascimento.day,
                'idade_completar': idade,
                'classe_nome': usuario.classe.nome if usuario.classe else None,
                'email': usuario.email,
                'telefone': usuario.telefone
            })
    
    # Ordenar
    if ordenacao == 'nome':
        aniversariantes.sort(key=lambda x: x['nome'].upper())
    else:  # ordenacao == 'data'
        aniversariantes.sort(key=lambda x: x['dia_aniversario'])
    
    # Buscar nome da empresa
    empresa_nome = None
    if is_master and empresa_id:
        empresa = db.query(Sindicato).filter(Sindicato.id == empresa_id).first()
        if empresa:
            empresa_nome = empresa.nome_fantasia or empresa.razao_social
    else:
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            empresa = db.query(Sindicato).filter(Sindicato.id == empresa_id_user).first()
            if empresa:
                empresa_nome = empresa.nome_fantasia or empresa.razao_social
    
    # Converter para schema
    aniversariantes_items = [AniversarianteItem(**item) for item in aniversariantes]
    
    return RelatorioAniversariantes(
        mes=mes,
        ano=ano,
        mes_nome=MESES.get(mes, f"Mês {mes}"),
        total_aniversariantes=len(aniversariantes_items),
        aniversariantes=aniversariantes_items,
        empresa_nome=empresa_nome
    )


@router.get("/exportar/csv")
def exportar_relatorio_aniversariantes_csv(
    mes: int = Query(..., ge=1, le=12, description="Mês (1-12)"),
    ano: Optional[int] = Query(None, description="Ano (se não informado, usa ano atual)"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    apenas_ativos: bool = Query(True, description="Filtrar apenas usuários ativos"),
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes (lista de IDs)"),
    ordenacao: str = Query("data", description="Ordenação: 'nome' ou 'data'"),
    incluir_email: bool = Query(True, description="Incluir coluna de email"),
    incluir_telefone: bool = Query(True, description="Incluir coluna de telefone"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Exportar relatório de aniversariantes em formato CSV"""
    
    relatorio = obter_relatorio_aniversariantes(
        mes=mes, ano=ano, empresa_id=empresa_id,
        apenas_ativos=apenas_ativos, classe_ids=classe_ids,
        ordenacao=ordenacao, db=db, current_user=current_user
    )
    
    csv_output = gerar_csv_aniversariantes(
        relatorio.dict(), 
        relatorio.empresa_nome,
        incluir_email=incluir_email,
        incluir_telefone=incluir_telefone
    )
    nome_arquivo = f"relatorio_aniversariantes_{mes:02d}_{ano}.csv"
    
    def iter_csv():
        csv_output.seek(0)
        yield csv_output.read()
        csv_output.close()
    
    return StreamingResponse(
        iter_csv(),
        media_type="text/csv; charset=utf-8-sig",
        headers={"Content-Disposition": f"attachment; filename={nome_arquivo}"}
    )


@router.get("/exportar/pdf")
def exportar_relatorio_aniversariantes_pdf(
    mes: int = Query(..., ge=1, le=12, description="Mês (1-12)"),
    ano: Optional[int] = Query(None, description="Ano (se não informado, usa ano atual)"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    apenas_ativos: bool = Query(True, description="Filtrar apenas usuários ativos"),
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes (lista de IDs)"),
    ordenacao: str = Query("data", description="Ordenação: 'nome' ou 'data'"),
    incluir_email: bool = Query(True, description="Incluir coluna de email"),
    incluir_telefone: bool = Query(True, description="Incluir coluna de telefone"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Exportar relatório de aniversariantes em formato PDF"""
    
    relatorio = obter_relatorio_aniversariantes(
        mes=mes, ano=ano, empresa_id=empresa_id,
        apenas_ativos=apenas_ativos, classe_ids=classe_ids,
        ordenacao=ordenacao, db=db, current_user=current_user
    )
    
    try:
        pdf_buffer = gerar_pdf_aniversariantes(
            relatorio.dict(),
            relatorio.empresa_nome,
            incluir_email=incluir_email,
            incluir_telefone=incluir_telefone
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar PDF: {str(e)}"
        )
    
    nome_arquivo = f"relatorio_aniversariantes_{mes:02d}_{ano}.pdf"
    
    def iter_pdf():
        pdf_buffer.seek(0)
        yield pdf_buffer.read()
        pdf_buffer.close()
    
    return StreamingResponse(
        iter_pdf(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={nome_arquivo}"}
    )

