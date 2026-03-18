-- Script para atualizar banco de dados com novos campos

-- Adicionar campos ao modelo Usuario
ALTER TABLE usuarios 
ADD COLUMN IF NOT EXISTS pendente_aprovacao BOOLEAN DEFAULT FALSE,
ADD COLUMN IF NOT EXISTS token_recuperacao VARCHAR(255) NULL,
ADD COLUMN IF NOT EXISTS token_recuperacao_expira TIMESTAMP NULL;

-- Atualizar usuários existentes para não ter pendência
UPDATE usuarios SET pendente_aprovacao = FALSE WHERE pendente_aprovacao IS NULL;

-- Adicionar campos ao modelo Sindicato
ALTER TABLE sindicato
ADD COLUMN IF NOT EXISTS email_smtp VARCHAR(255) NULL,
ADD COLUMN IF NOT EXISTS senha_smtp VARCHAR(255) NULL,
ADD COLUMN IF NOT EXISTS servidor_smtp VARCHAR(255) NULL,
ADD COLUMN IF NOT EXISTS porta_smtp INTEGER NULL,
ADD COLUMN IF NOT EXISTS usar_tls BOOLEAN DEFAULT TRUE;

-- Adicionar campos ao modelo LogExclusao
ALTER TABLE logs_exclusao
ADD COLUMN IF NOT EXISTS restaurado BOOLEAN DEFAULT FALSE,
ADD COLUMN IF NOT EXISTS restaurado_por INTEGER NULL,
ADD COLUMN IF NOT EXISTS data_restauracao TIMESTAMP NULL;

-- Adicionar foreign key para restaurado_por
ALTER TABLE logs_exclusao
ADD CONSTRAINT IF NOT EXISTS logs_exclusao_ibfk_2 
FOREIGN KEY (restaurado_por) REFERENCES usuarios(id) ON DELETE SET NULL;

-- Corrigir constraint do excluido_por se necessário
-- Primeiro remover a constraint antiga se existir
ALTER TABLE logs_exclusao 
DROP FOREIGN KEY IF EXISTS logs_exclusao_ibfk_1;

-- Permitir NULL no excluido_por
ALTER TABLE logs_exclusao 
MODIFY excluido_por INTEGER NULL;

-- Recriar foreign key corretamente
ALTER TABLE logs_exclusao
ADD CONSTRAINT logs_exclusao_ibfk_1 
FOREIGN KEY (excluido_por) REFERENCES usuarios(id) ON DELETE SET NULL;


