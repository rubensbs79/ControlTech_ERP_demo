-- Migration para adicionar empresa_id na tabela contribuicoes
-- Execute este script no banco de dados MySQL

USE erp_sindicato;

-- Adicionar campo empresa_id na tabela contribuicoes
ALTER TABLE contribuicoes 
ADD COLUMN empresa_id INT NULL,
ADD INDEX idx_contribuicoes_empresa_id (empresa_id),
ADD CONSTRAINT fk_contribuicoes_empresa FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE;

-- Atualizar contribuições existentes para vincular à empresa do usuário
-- Se o usuário tiver empresa_id, usar essa empresa
-- Caso contrário, usar a primeira empresa (ID 1)
UPDATE contribuicoes c
INNER JOIN usuarios u ON c.usuario_id = u.id
SET c.empresa_id = COALESCE(u.empresa_id, 1)
WHERE c.empresa_id IS NULL;

SELECT 'Migration concluída com sucesso!' AS resultado;





