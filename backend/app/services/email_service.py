import smtplib
import os
import io
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional
from sqlalchemy.orm import Session
from app.models.sindicato import Sindicato
from app.core.config import settings


def obter_config_smtp(db: Session) -> Optional[dict]:
    """Obtém configurações SMTP do sindicato"""
    sindicato = db.query(Sindicato).first()
    
    if not sindicato or not sindicato.email_smtp:
        return None
    
    return {
        "email": sindicato.email_smtp,
        "senha": sindicato.senha_smtp,
        "servidor": sindicato.servidor_smtp or "smtp.gmail.com",
        "porta": sindicato.porta_smtp or 587,
        "usar_tls": sindicato.usar_tls if sindicato.usar_tls is not None else True,
        "email_remetente": sindicato.email,
        "nome_sindicato": sindicato.nome_fantasia or sindicato.razao_social,
        "nome_sistema": sindicato.nome_sistema or "ERP Sindicato"
    }


def enviar_email(
    db: Session,
    destinatario: str,
    assunto: str,
    corpo_html: str,
    corpo_texto: Optional[str] = None
) -> bool:
    """Envia email usando configurações SMTP do sindicato"""
    config = obter_config_smtp(db)
    
    if not config:
        raise Exception("Configurações de email não encontradas. Configure o email SMTP no cadastro do sindicato.")
    
    try:
        # Criar mensagem
        msg = MIMEMultipart('alternative')
        msg['Subject'] = assunto
        msg['From'] = f"{config['nome_sindicato']} <{config['email']}>"
        msg['To'] = destinatario
        
        # Adicionar corpo do email
        if corpo_texto:
            part1 = MIMEText(corpo_texto, 'plain')
            msg.attach(part1)
        
        part2 = MIMEText(corpo_html, 'html')
        msg.attach(part2)
        
        # Conectar ao servidor SMTP
        server = smtplib.SMTP(config['servidor'], config['porta'])
        
        if config['usar_tls']:
            server.starttls()
        
        # Fazer login
        server.login(config['email'], config['senha'])
        
        # Enviar email
        server.send_message(msg)
        server.quit()
        
        return True
    except Exception as e:
        raise Exception(f"Erro ao enviar email: {str(e)}")


def enviar_email_recuperacao_senha(
    db: Session,
    email_usuario: str,
    nome_usuario: str,
    token: str,
    base_url: Optional[str] = None
) -> bool:
    """Envia email de recuperação de senha"""
    config = obter_config_smtp(db)
    nome_sistema = config.get("nome_sistema", "ERP Sindicato") if config else "ERP Sindicato"
    
    if base_url is None:
        base_url = settings.FRONTEND_URL
    url_recuperacao = f"{base_url}/recuperar-senha?token={token}"
    
    assunto = f"Recuperação de Senha - {nome_sistema}"
    
    corpo_html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
          <h2 style="color: #1976d2;">Recuperação de Senha</h2>
          <p>Olá, {nome_usuario}!</p>
          <p>Você solicitou a recuperação de senha. Clique no botão abaixo para redefinir sua senha:</p>
          <div style="text-align: center; margin: 30px 0;">
            <a href="{url_recuperacao}" 
               style="background-color: #1976d2; color: white; padding: 12px 30px; 
                      text-decoration: none; border-radius: 5px; display: inline-block;">
              Redefinir Senha
            </a>
          </div>
          <p>Ou copie e cole o link abaixo no seu navegador:</p>
          <p style="word-break: break-all; color: #666; font-size: 12px;">{url_recuperacao}</p>
          <p><strong>Este link expira em 1 hora.</strong></p>
          <p>Se você não solicitou esta recuperação, ignore este email.</p>
          <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
          <p style="font-size: 12px; color: #999;">Este é um email automático, por favor não responda.</p>
        </div>
      </body>
    </html>
    """
    
    corpo_texto = f"""
    Recuperação de Senha
    
    Olá, {nome_usuario}!
    
    Você solicitou a recuperação de senha. Acesse o link abaixo para redefinir sua senha:
    
    {url_recuperacao}
    
    Este link expira em 1 hora.
    
    Se você não solicitou esta recuperação, ignore este email.
    """
    
    return enviar_email(db, email_usuario, assunto, corpo_html, corpo_texto)


def enviar_email_aprovacao_cadastro(
    db: Session,
    email_usuario: str,
    nome_usuario: str,
    base_url: Optional[str] = None
) -> bool:
    """Envia email informando que o cadastro foi aprovado"""
    config = obter_config_smtp(db)
    nome_sistema = config.get("nome_sistema", "ERP Sindicato") if config else "ERP Sindicato"
    
    if base_url is None:
        base_url = settings.FRONTEND_URL
    url_login = f"{base_url}/login"
    
    assunto = f"Cadastro Aprovado - {nome_sistema}"
    
    corpo_html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
          <h2 style="color: #2e7d32;">Cadastro Aprovado!</h2>
          <p>Olá, {nome_usuario}!</p>
          <p>Seu cadastro no sistema {nome_sistema} foi <strong>aprovado</strong> pelo administrador.</p>
          <p>Agora você pode acessar o sistema usando suas credenciais de login.</p>
          <div style="text-align: center; margin: 30px 0;">
            <a href="{url_login}" 
               style="background-color: #2e7d32; color: white; padding: 12px 30px; 
                      text-decoration: none; border-radius: 5px; display: inline-block;">
              Acessar Sistema
            </a>
          </div>
          <p>Ou acesse: <a href="{url_login}">{url_login}</a></p>
          <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
          <p style="font-size: 12px; color: #999;">Este é um email automático, por favor não responda.</p>
        </div>
      </body>
    </html>
    """
    
    corpo_texto = f"""
    Cadastro Aprovado!
    
    Olá, {nome_usuario}!
    
    Seu cadastro no sistema {nome_sistema} foi aprovado pelo administrador.
    
    Agora você pode acessar o sistema usando suas credenciais de login.
    
    Acesse: {url_login}
    """
    
    return enviar_email(db, email_usuario, assunto, corpo_html, corpo_texto)


def enviar_email_solicitacao_cadastro(
    db: Session,
    email_usuario: str,
    nome_usuario: str
) -> bool:
    """Envia email confirmando solicitação de cadastro"""
    config = obter_config_smtp(db)
    nome_sistema = config.get("nome_sistema", "ERP Sindicato") if config else "ERP Sindicato"
    
    assunto = f"Solicitação de Cadastro Recebida - {nome_sistema}"
    
    corpo_html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
          <h2 style="color: #1976d2;">Solicitação de Cadastro Recebida</h2>
          <p>Olá, {nome_usuario}!</p>
          <p>Sua solicitação de cadastro no sistema {nome_sistema} foi recebida com sucesso.</p>
          <p>Seu cadastro está <strong>pendente de aprovação</strong> pelo administrador.</p>
          <p>Você receberá um email quando seu cadastro for aprovado.</p>
          <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
          <p style="font-size: 12px; color: #999;">Este é um email automático, por favor não responda.</p>
        </div>
      </body>
    </html>
    """
    
    corpo_texto = f"""
    Solicitação de Cadastro Recebida
    
    Olá, {nome_usuario}!
    
    Sua solicitação de cadastro no sistema {nome_sistema} foi recebida com sucesso.
    
    Seu cadastro está pendente de aprovação pelo administrador.
    Você receberá um email quando seu cadastro for aprovado.
    """
    
    return enviar_email(db, email_usuario, assunto, corpo_html, corpo_texto)


def enviar_email_com_anexo(
    db: Session,
    destinatario: str,
    assunto: str,
    corpo_html: str,
    arquivo_anexo_path: str,
    nome_anexo: str,
    corpo_texto: Optional[str] = None
) -> bool:
    """Envia email com anexo usando configurações SMTP do sindicato"""
    config = obter_config_smtp(db)
    
    if not config:
        raise Exception("Configurações de email não encontradas. Configure o email SMTP no cadastro do sindicato.")
    
    try:
        # Criar mensagem
        msg = MIMEMultipart()
        msg['Subject'] = assunto
        msg['From'] = f"{config['nome_sindicato']} <{config['email']}>"
        msg['To'] = destinatario
        
        # Adicionar corpo do email
        if corpo_texto:
            part1 = MIMEText(corpo_texto, 'plain')
            msg.attach(part1)
        
        part2 = MIMEText(corpo_html, 'html')
        msg.attach(part2)
        
        # Adicionar anexo
        try:
            with open(arquivo_anexo_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {nome_anexo}',
            )
            msg.attach(part)
        except Exception as e:
            print(f"Aviso: Não foi possível anexar arquivo {arquivo_anexo_path}: {e}")
            # Continua enviando email sem anexo
        
        # Conectar ao servidor SMTP
        server = smtplib.SMTP(config['servidor'], config['porta'])
        
        if config['usar_tls']:
            server.starttls()
        
        # Fazer login
        server.login(config['email'], config['senha'])
        
        # Enviar email
        server.send_message(msg)
        server.quit()
        
        return True
    except Exception as e:
        raise Exception(f"Erro ao enviar email: {str(e)}")


def enviar_email_recibo_contribuicao(
    db: Session,
    email_contribuinte: str,
    nome_contribuinte: str,
    recibo_buffer: io.BytesIO,
    data_contribuicao: str,
    valor_contribuicao: str,
    nome_empresa: str,
    referencia_contas_receber: Optional[str] = None,
    referencia_tabela_ar: Optional[dict] = None,
) -> bool:
    """Envia email com recibo de contribuição anexado"""
    config = obter_config_smtp(db)
    
    if not config:
        raise Exception("Configurações de email não encontradas. Configure o email SMTP no cadastro do sindicato.")
    
    assunto = f"Recibo de Contribuição - {nome_empresa}"
    
    from app.services.recibo_service import (
        email_html_referencia_tabela_ar,
        email_texto_referencia_tabela_ar,
    )

    ref_html = ""
    ref_txt = ""
    if referencia_tabela_ar:
        ref_html = email_html_referencia_tabela_ar(referencia_tabela_ar)
        ref_txt = "\n\n" + email_texto_referencia_tabela_ar(referencia_tabela_ar) + "\n"
    elif referencia_contas_receber and str(referencia_contas_receber).strip():
        ref_esc = str(referencia_contas_receber).strip()
        ref_html = f"<p><strong>Contas a receber:</strong> {ref_esc}</p>"
        ref_txt = f"\n\nContas a receber: {ref_esc}\n"

    corpo_html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
          <h2 style="color: #1976d2;">Recibo de Contribuição</h2>
          <p>Olá, {nome_contribuinte}!</p>
          <p>Informamos que sua contribuição foi <strong>aprovada</strong> e o recibo está disponível em anexo.</p>
          <p><strong>Detalhes da contribuição:</strong></p>
          <ul>
            <li>Data: {data_contribuicao}</li>
            <li>Valor: {valor_contribuicao}</li>
          </ul>
          {ref_html}
          <p>Você pode visualizar e imprimir o recibo através do arquivo PDF em anexo.</p>
          <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
          <p style="font-size: 12px; color: #999;">Este é um email automático, por favor não responda.</p>
        </div>
      </body>
    </html>
    """
    
    corpo_texto = f"""
    Recibo de Contribuição
    
    Olá, {nome_contribuinte}!
    
    Informamos que sua contribuição foi aprovada e o recibo está disponível em anexo.
    
    Detalhes da contribuição:
    - Data: {data_contribuicao}
    - Valor: {valor_contribuicao}
    {ref_txt}
    Você pode visualizar e imprimir o recibo através do arquivo PDF em anexo.
    """
    
    try:
        # Criar mensagem
        msg = MIMEMultipart()
        msg['Subject'] = assunto
        msg['From'] = f"{nome_empresa} <{config['email']}>"
        msg['To'] = email_contribuinte
        
        # Adicionar corpo do email
        part1 = MIMEText(corpo_texto, 'plain')
        msg.attach(part1)
        
        part2 = MIMEText(corpo_html, 'html')
        msg.attach(part2)
        
        # Adicionar anexo (recibo PDF)
        part = MIMEBase('application', 'pdf')
        recibo_buffer.seek(0)
        part.set_payload(recibo_buffer.read())
        
        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename=recibo_contribuicao_{data_contribuicao.replace("/", "_")}.pdf',
        )
        msg.attach(part)
        
        # Conectar ao servidor SMTP
        server = smtplib.SMTP(config['servidor'], config['porta'])
        
        if config['usar_tls']:
            server.starttls()
        
        # Fazer login
        server.login(config['email'], config['senha'])
        
        # Enviar email
        server.send_message(msg)
        server.quit()
        
        return True
    except Exception as e:
        raise Exception(f"Erro ao enviar email: {str(e)}")
