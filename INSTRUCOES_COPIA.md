# 📦 Instruções para Copiar Aplicação para Pasta Local

## Opção 1: Usar SCP (Recomendado)

Execute no seu Mac:

```bash
# Criar diretório de destino
mkdir -p /Users/pge/Documents/cursor/sis_financeiro

# Copiar do servidor (ajuste o IP e usuário conforme necessário)
scp -r usuario@servidor:/opt/ControlTech_ERP/* /Users/pge/Documents/cursor/sis_financeiro/

# OU copiar o arquivo compactado e descompactar localmente:
scp usuario@servidor:/opt/ControlTech_ERP_completo_*.tar.gz /Users/pge/Documents/cursor/
cd /Users/pge/Documents/cursor/
tar -xzf ControlTech_ERP_completo_*.tar.gz -C sis_financeiro/
```

## Opção 2: Usar rsync (Mais eficiente)

Execute no seu Mac:

```bash
# Criar diretório de destino
mkdir -p /Users/pge/Documents/cursor/sis_financeiro

# Copiar excluindo node_modules, venv, etc
rsync -av --progress \
    --exclude='node_modules' \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='dist' \
    --exclude='*.log' \
    --exclude='.env' \
    usuario@servidor:/opt/ControlTech_ERP/ \
    /Users/pge/Documents/cursor/sis_financeiro/
```

## Opção 3: Baixar arquivo compactado

1. O arquivo compactado está em: `/opt/ControlTech_ERP_completo_*.tar.gz`
2. Baixe via SCP ou interface web
3. Descompacte localmente:

```bash
cd /Users/pge/Documents/cursor/
tar -xzf ControlTech_ERP_completo_*.tar.gz
mv ControlTech_ERP sis_financeiro
```

## Após copiar, instalar dependências:

### Backend:
```bash
cd /Users/pge/Documents/cursor/sis_financeiro/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Frontend:
```bash
cd /Users/pge/Documents/cursor/sis_financeiro/frontend
npm install
```

## Arquivos excluídos da cópia:
- `node_modules/` (instalar com npm install)
- `venv/` (criar novo ambiente virtual)
- `__pycache__/` e `*.pyc` (arquivos temporários)
- `.git/` (histórico git)
- `dist/` (build do frontend)
- `*.log` (logs)
- `.env` (configurações locais - criar novo)
- `uploads/comprovantes/*` e `uploads/logos/*` (arquivos de upload)
