-- Migration para suporte multi-empresa
-- Execute este script no banco de dados MySQL

USE erp_sindicato;

-- Adicionar campo empresa_id na tabela usuarios
ALTER TABLE usuarios 
ADD COLUMN empresa_id INT NULL,
ADD COLUMN is_master BOOLEAN DEFAULT FALSE,
ADD INDEX idx_usuarios_empresa_id (empresa_id),
ADD INDEX idx_usuarios_is_master (is_master),
ADD CONSTRAINT fk_usuarios_empresa FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE;

-- Remover unique constraint de cpf e email para permitir múltiplas empresas
ALTER TABLE usuarios DROP INDEX IF EXISTS cpf;
ALTER TABLE usuarios DROP INDEX IF EXISTS email;
ALTER TABLE usuarios ADD INDEX idx_usuarios_cpf (cpf);
ALTER TABLE usuarios ADD INDEX idx_usuarios_email (email);

-- Adicionar campo empresa_id na tabela classes
ALTER TABLE classes 
ADD COLUMN empresa_id INT NULL,
ADD INDEX idx_classes_empresa_id (empresa_id),
ADD CONSTRAINT fk_classes_empresa FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE;

-- Remover unique constraint de nome em classes para permitir múltiplas empresas
ALTER TABLE classes DROP INDEX IF EXISTS nome;
ALTER TABLE classes ADD INDEX idx_classes_nome (nome);

-- Adicionar campo empresa_id na tabela categorias_contribuicao
ALTER TABLE categorias_contribuicao 
ADD COLUMN empresa_id INT NULL,
ADD INDEX idx_categorias_empresa_id (empresa_id),
ADD CONSTRAINT fk_categorias_empresa FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE;

-- Adicionar campo empresa_id em outras tabelas principais (se necessário)
-- Descomente conforme necessário:

-- ALTER TABLE contribuicoes ADD COLUMN empresa_id INT NULL;
-- ALTER TABLE contribuicoes ADD INDEX idx_contribuicoes_empresa_id (empresa_id);
-- ALTER TABLE contribuicoes ADD CONSTRAINT fk_contribuicoes_empresa FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE;

-- ALTER TABLE despesas ADD COLUMN empresa_id INT NULL;
-- ALTER TABLE despesas ADD INDEX idx_despesas_empresa_id (empresa_id);
-- ALTER TABLE despesas ADD CONSTRAINT fk_despesas_empresa FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE;

SELECT 'Migration concluída com sucesso!' AS resultado;






