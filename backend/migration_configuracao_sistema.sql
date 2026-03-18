-- Migration para criar tabela de configurações globais do sistema
-- Esta tabela armazena configurações que não são específicas de nenhuma empresa

CREATE TABLE IF NOT EXISTS configuracao_sistema (
    id INT PRIMARY KEY DEFAULT 1,
    logomarca_login_path VARCHAR(500) NULL,
    titulo_sistema VARCHAR(255) NULL DEFAULT 'ERP Sindicato',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CHECK (id = 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Inserir registro padrão se não existir
INSERT INTO configuracao_sistema (id, titulo_sistema)
VALUES (1, 'ERP Sindicato')
ON DUPLICATE KEY UPDATE titulo_sistema = VALUES(titulo_sistema);



