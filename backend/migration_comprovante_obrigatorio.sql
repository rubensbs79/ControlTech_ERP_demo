USE erp_sindicato;

-- Adicionar coluna comprovante_obrigatorio na tabela empresa
ALTER TABLE empresa
ADD COLUMN comprovante_obrigatorio BOOLEAN NOT NULL DEFAULT TRUE;

-- Definir valor padrão para registros existentes (obrigatório por padrão)
UPDATE empresa SET comprovante_obrigatorio = TRUE WHERE comprovante_obrigatorio IS NULL;

SELECT 'Migration de comprovante_obrigatorio concluída com sucesso!' AS resultado;



