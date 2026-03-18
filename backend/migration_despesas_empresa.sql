USE erp_sindicato;

-- Adicionar empresa_id à tabela despesas
ALTER TABLE despesas 
ADD COLUMN empresa_id INT NULL,
ADD INDEX idx_despesas_empresa_id (empresa_id),
ADD CONSTRAINT fk_despesas_empresa FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE;

-- Atualizar despesas existentes para empresa_id = 1 (empresa demo)
UPDATE despesas SET empresa_id = 1 WHERE empresa_id IS NULL;

SELECT 'Migration de empresa_id para despesas concluída com sucesso!' AS resultado;





