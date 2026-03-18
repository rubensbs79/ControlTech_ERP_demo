-- Migration para criar tabela classes e atualizar usuarios
-- Execute este script SQL diretamente no seu banco de dados MySQL

-- 1. Criar tabela classes
CREATE TABLE IF NOT EXISTS classes (
    id INTEGER AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL UNIQUE,
    descricao TEXT,
    ativo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_nome (nome)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Inserir classes iniciais
INSERT IGNORE INTO classes (nome, descricao, ativo) VALUES
('Classe_Padrao', 'Classe padrão para usuários existentes', TRUE),
('Especialista de Execução Penal', 'Especialista de Execução Penal', TRUE),
('Analista de Especialista de Execução Penal', 'Analista de Especialista de Execução Penal', TRUE);

-- 3. Adicionar coluna classe_id na tabela usuarios (se não existir)
-- Nota: Se a coluna já existir, este comando vai dar erro, mas pode ser ignorado
ALTER TABLE usuarios ADD COLUMN classe_id INTEGER NULL;

-- 4. Atualizar usuários existentes para usar Classe_Padrao
UPDATE usuarios 
SET classe_id = (SELECT id FROM classes WHERE nome = 'Classe_Padrao' LIMIT 1)
WHERE classe_id IS NULL;

-- 5. Adicionar ForeignKey constraint (opcional, mas recomendado)
-- Descomente a linha abaixo após verificar que tudo está funcionando:
-- ALTER TABLE usuarios 
-- ADD CONSTRAINT fk_usuario_classe 
-- FOREIGN KEY (classe_id) REFERENCES classes(id);

