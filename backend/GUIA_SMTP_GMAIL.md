# 📧 Guia de Configuração de Email SMTP - Gmail

## 🔍 Problema Encontrado

O Gmail está exigindo uma **senha de aplicativo** (Application-specific password) em vez da senha normal da conta.

## ✅ Solução: Criar Senha de Aplicativo

### Passo 1: Acessar Configurações do Google

Acesse: **https://myaccount.google.com/apppasswords**

### Passo 2: Ativar Verificação em Duas Etapas (se necessário)

Se você ainda não ativou a verificação em duas etapas:

1. Vá para: **https://myaccount.google.com/security**
2. Em "Como fazer login no Google", clique em **Verificação em duas etapas**
3. Siga as instruções para ativar

### Passo 3: Criar Senha de Aplicativo

1. Acesse: **https://myaccount.google.com/apppasswords**
2. Selecione:
   - **App**: Mail
   - **Dispositivo**: Outro (nome personalizado)
   - **Nome**: Digite "ERP Sindicato"
3. Clique em **Gerar**
4. **COPIE A SENHA GERADA** (16 caracteres, sem espaços)
   - Exemplo: `abcd efgh ijkl mnop` → use `abcdefghijklmnop`

### Passo 4: Configurar no Sistema

#### Opção A: Via Interface Web

1. Acesse o sistema como administrador
2. Vá em **Sindicato** no menu lateral
3. Preencha os campos de configuração de email:
   - **Email SMTP**: seuemail@gmail.com
   - **Senha SMTP**: cole a senha de app gerada (16 caracteres)
   - **Servidor SMTP**: smtp.gmail.com (já configurado)
   - **Porta SMTP**: 587 (já configurado)
   - **Usar TLS**: deixe marcado
4. Clique em **Salvar**

#### Opção B: Via Script (se necessário)

```bash
cd backend
source venv/bin/activate
python configurar_smtp.py
```

### Passo 5: Testar Envio de Email

```bash
cd backend
source venv/bin/activate
python test_email.py rubensbs@gmail.com
```

## 🔧 Configurações do Gmail

| Campo | Valor |
|-------|-------|
| **Servidor SMTP** | smtp.gmail.com |
| **Porta** | 587 |
| **TLS/SSL** | Sim (TLS) |
| **Autenticação** | Sim |
| **Email** | seuemail@gmail.com |
| **Senha** | Senha de aplicativo (16 caracteres) |

## ⚠️ Importante

- **NÃO use a senha normal da sua conta Google**
- Use apenas a **senha de aplicativo** gerada
- A senha de app tem 16 caracteres (sem espaços)
- Guarde a senha em local seguro
- Você pode gerar múltiplas senhas de app

## 🔒 Segurança

- As senhas de app são específicas para cada aplicativo
- Você pode revogar uma senha de app a qualquer momento
- Se suspeitar que sua senha foi comprometida, revogue-a e crie uma nova

## 📞 Suporte

Se tiver problemas:

1. Verifique se a verificação em duas etapas está ativada
2. Confirme que copiou a senha corretamente (sem espaços)
3. Verifique se o email SMTP está correto
4. Teste a conexão com o script de teste

## ✅ Verificação Final

Após configurar, você deve ver:

```
✅ Email enviado com sucesso!
📬 Verifique a caixa de entrada do destinatário.
```






