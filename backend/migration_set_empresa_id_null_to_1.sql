-- Migration: Atualizar contribuições com empresa_id NULL para empresa_id = 1
-- Data: 2025-01-20

-- Atualizar contribuições com empresa_id NULL para empresa_id = 1
UPDATE contribuicoes
SET empresa_id = 1
WHERE empresa_id IS NULL;

-- Verificar quantas contribuições foram atualizadas
SELECT COUNT(*) as total_atualizadas
FROM contribuicoes
WHERE empresa_id = 1 AND updated_at >= NOW() - INTERVAL 1 MINUTE;

-- Verificar se ainda há contribuições com empresa_id NULL
SELECT COUNT(*) as ainda_null
FROM contribuicoes
WHERE empresa_id IS NULL;



