import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.auth import (
    LoginRequest, Token, RecuperarSenhaRequest, 
    RedefinirSenhaRequest, CadastroPublicoRequest,
    LoginResponse, EmpresaSelecao, LoginComEmpresaRequest
)
from app.schemas.usuario import UsuarioResponse
from app.services.auth_service import authenticate_user, create_token_for_user, get_user_empresas
from app.api.deps import get_current_user
from app.models.usuario import Usuario, TipoUsuario
from app.models.sindicato import Sindicato
from app.core.security import get_password_hash, verify_password
from app.services.email_service import (
    enviar_email_recuperacao_senha,
    enviar_email_solicitacao_cadastro,
    enviar_email_aprovacao_cadastro
)
from app.schemas.usuario import UsuarioCreate

router = APIRouter()


def _usuario_eh_master(u: Usuario) -> bool:
    if getattr(u, "is_master", False):
        return True
    t = (u.tipo_usuario_str or "").lower().strip() if hasattr(u, "tipo_usuario_str") else ""
    return t == "master"


@router.post("/login", response_model=LoginResponse)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """Endpoint de login - retorna token ou lista de empresas se múltiplas"""
    # Buscar todos os usuários com aquele email
    usuarios = db.query(Usuario).filter(Usuario.email == login_data.email).all()
    
    if not usuarios:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos"
        )
    
    # Senha pode bater em qualquer linha com o mesmo email (não só usuarios[0]).
    com_senha_ok = [u for u in usuarios if verify_password(login_data.senha, u.senha_hash)]
    if not com_senha_ok:
        print(f"❌ Senha inválida para {login_data.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos"
        )
    
    candidato = next((u for u in com_senha_ok if _usuario_eh_master(u)), None)
    user = candidato if candidato is not None else com_senha_ok[0]
    print(f"🔐 Login ok: email={login_data.email}, usuario_id={user.id}, master={_usuario_eh_master(user)}")
    
    # Master: mesma regra de tenant que os demais — 1 empresa no sistema → token direto; várias → escolher antes do token
    if _usuario_eh_master(user):
        if not user.ativo:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuário inativo"
            )
        pendente = getattr(user, 'pendente_aprovacao', False)
        if pendente is True:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cadastro pendente de aprovação do administrador"
            )
        todas = db.query(Sindicato).order_by(Sindicato.id.asc()).all()
        empresas_selecao = [
            EmpresaSelecao(id=e.id, nome_fantasia=e.nome_fantasia, razao_social=e.razao_social)
            for e in todas
        ]
        if len(todas) == 0:
            token = create_token_for_user(user)
            return LoginResponse(requires_empresa_selection=False, token=token, empresas=None)
        if len(todas) == 1:
            token = create_token_for_user(user)
            return LoginResponse(requires_empresa_selection=False, token=token, empresas=empresas_selecao)
        return LoginResponse(requires_empresa_selection=True, empresas=empresas_selecao, token=None)

    # Não-master: uma empresa vinculada ao usuário → token direto; várias linhas (mesmo e-mail) → escolher empresa
    empresas_disponiveis = get_user_empresas(db, login_data.email)
    empresas_ativas = [
        e for e in empresas_disponiveis
        if any(u.empresa_id == e.id and u.ativo and not getattr(u, 'pendente_aprovacao', False) for u in usuarios)
    ]

    if not empresas_ativas:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Nenhuma empresa disponível para acesso"
        )

    empresas_selecao = [
        EmpresaSelecao(id=e.id, nome_fantasia=e.nome_fantasia, razao_social=e.razao_social)
        for e in empresas_ativas
    ]

    if len(empresas_ativas) == 1:
        alvo = next(
            (
                u for u in usuarios
                if u.empresa_id == empresas_ativas[0].id
                and u.ativo
                and not getattr(u, 'pendente_aprovacao', False)
            ),
            None,
        )
        if not alvo:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Nenhuma empresa disponível para acesso"
            )
        token = create_token_for_user(alvo)
        return LoginResponse(requires_empresa_selection=False, token=token, empresas=empresas_selecao)

    return LoginResponse(
        requires_empresa_selection=True,
        empresas=empresas_selecao,
        token=None
    )


@router.post("/login-com-empresa", response_model=Token)
def login_com_empresa(login_data: LoginComEmpresaRequest, db: Session = Depends(get_db)):
    """Endpoint para completar login com empresa selecionada"""
    # Buscar usuário específico da empresa
    user = db.query(Usuario).filter(
        Usuario.email == login_data.email,
        Usuario.empresa_id == login_data.empresa_id
    ).first()

    # Admin com empresa_id NULL no cadastro: uma linha só — usa a empresa escolhida na tela
    if not user:
        por_email = db.query(Usuario).filter(Usuario.email == login_data.email).all()
        sem_empresa = [u for u in por_email if u.empresa_id is None]
        if len(sem_empresa) == 1 and not _usuario_eh_master(sem_empresa[0]):
            user = sem_empresa[0]

    # Master costuma ter empresa_id NULL: permite escolher tenant se a empresa existir e a senha bater no cadastro master
    if not user:
        por_email = db.query(Usuario).filter(Usuario.email == login_data.email).all()
        master_row = next((u for u in por_email if _usuario_eh_master(u)), None)
        if master_row and _usuario_eh_master(master_row):
            existe_empresa = db.query(Sindicato).filter(Sindicato.id == login_data.empresa_id).first()
            if not existe_empresa:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Empresa não encontrada"
                )
            user = master_row
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuário não encontrado para esta empresa"
            )
    
    # Verificar senha
    if not verify_password(login_data.senha, user.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos"
        )
    
    # Verificar se está ativo e aprovado
    if not user.ativo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário inativo"
        )
    pendente = getattr(user, 'pendente_aprovacao', False)
    if pendente is True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cadastro pendente de aprovação do administrador"
        )

    # Persistir vínculo com a empresa escolhida (admin/operacional); master segue sem gravar tenant no cadastro
    if not _usuario_eh_master(user) and user.empresa_id is None and login_data.empresa_id is not None:
        user.empresa_id = int(login_data.empresa_id)
        db.commit()
        db.refresh(user)

    token = create_token_for_user(user)
    return token


@router.get("/me", response_model=UsuarioResponse)
def get_current_user_info(current_user: Usuario = Depends(get_current_user)):
    """Retorna informações do usuário logado"""
    # Usar from_orm para evitar problemas de validação (especialmente CPF)
    return UsuarioResponse.from_orm(current_user)


@router.post("/heartbeat")
def heartbeat(current_user: Usuario = Depends(get_current_user)):
    """Endpoint de heartbeat para manter sessão ativa (atualiza último acesso)"""
    # O próprio fato de validar o token já atualiza a sessão
    # O frontend chama este endpoint periodicamente para indicar atividade
    return {"message": "Sessão ativa", "timestamp": datetime.utcnow().isoformat()}


@router.post("/logout")
def logout():
    """Endpoint de logout (client-side)"""
    return {"message": "Logout realizado com sucesso"}


@router.post("/recuperar-senha")
def recuperar_senha(
    request: RecuperarSenhaRequest,
    db: Session = Depends(get_db)
):
    """Solicitar recuperação de senha"""
    usuario = db.query(Usuario).filter(Usuario.email == request.email).first()
    
    # Sempre retorna sucesso para não expor se o email existe
    if not usuario:
        return {"message": "Se o email existir, você receberá um link de recuperação"}
    
    # Gerar token de recuperação
    token = secrets.token_urlsafe(32)
    usuario.token_recuperacao = token
    usuario.token_recuperacao_expira = datetime.utcnow() + timedelta(hours=1)
    db.commit()
    
    # Enviar email
    try:
        enviar_email_recuperacao_senha(
            db=db,
            email_usuario=usuario.email,
            nome_usuario=usuario.nome,
            token=token
        )
    except Exception as e:
        # Log do erro mas não expor ao usuário
        print(f"Erro ao enviar email: {str(e)}")
    
    return {"message": "Se o email existir, você receberá um link de recuperação"}


@router.post("/redefinir-senha")
def redefinir_senha(
    request: RedefinirSenhaRequest,
    db: Session = Depends(get_db)
):
    """Redefinir senha usando token"""
    usuario = db.query(Usuario).filter(
        Usuario.token_recuperacao == request.token
    ).first()
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido ou expirado"
        )
    
    if not usuario.token_recuperacao_expira:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido ou expirado"
        )
    
    if usuario.token_recuperacao_expira < datetime.utcnow():
        usuario.token_recuperacao = None
        usuario.token_recuperacao_expira = None
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token expirado. Solicite uma nova recuperação."
        )
    
    # Atualizar senha
    usuario.senha_hash = get_password_hash(request.nova_senha)
    usuario.token_recuperacao = None
    usuario.token_recuperacao_expira = None
    db.commit()
    
    return {"message": "Senha redefinida com sucesso"}


@router.post("/cadastro-publico", status_code=status.HTTP_201_CREATED)
def cadastro_publico(
    request: CadastroPublicoRequest,
    db: Session = Depends(get_db)
):
    """Cadastro público de usuário (pendente de aprovação)"""
    cpf_limpo = ''.join(filter(str.isdigit, request.cpf))
    
    # Verificar se email já existe na mesma empresa
    usuario_existente_email = db.query(Usuario).filter(
        Usuario.email == request.email,
        Usuario.empresa_id == request.empresa_id
    ).first()
    if usuario_existente_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email já cadastrado nesta empresa"
        )
    
    # Verificar se CPF já existe na mesma empresa
    usuario_existente_cpf = db.query(Usuario).filter(
        Usuario.cpf == cpf_limpo,
        Usuario.empresa_id == request.empresa_id
    ).first()
    if usuario_existente_cpf:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CPF já cadastrado nesta empresa"
        )
    
    # Validar empresa_id
    from app.models.sindicato import Sindicato
    empresa = db.query(Sindicato).filter(Sindicato.id == request.empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empresa não encontrada"
        )
    
    # Validar classe_id se fornecido (deve pertencer à empresa)
    if request.classe_id is not None:
        from app.models.classe import Classe
        classe = db.query(Classe).filter(
            Classe.id == request.classe_id, 
            Classe.ativo == True,
            Classe.empresa_id == request.empresa_id
        ).first()
        if not classe:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Classe não encontrada, inativa ou não pertence à empresa selecionada"
            )
    
    # Criar usuário pendente vinculado à empresa
    novo_usuario = Usuario(
        nome=request.nome,
        cpf=cpf_limpo,
        email=request.email,
        telefone=request.telefone,
        endereco=request.endereco,
        data_nascimento=request.data_nascimento,
        senha_hash=get_password_hash(request.senha),
        tipo_usuario=TipoUsuario.COMUM.value,
        ativo=True,
        pendente_aprovacao=True,
        empresa_id=request.empresa_id,
        classe_id=request.classe_id
    )
    
    db.add(novo_usuario)
    db.commit()
    db.refresh(novo_usuario)
    
    # Enviar email de confirmação
    try:
        enviar_email_solicitacao_cadastro(
            db=db,
            email_usuario=novo_usuario.email,
            nome_usuario=novo_usuario.nome
        )
    except Exception as e:
        # Log do erro mas não falhar o cadastro
        print(f"Erro ao enviar email: {str(e)}")
    
    return {"message": "Cadastro realizado com sucesso. Aguarde aprovação do administrador."}
