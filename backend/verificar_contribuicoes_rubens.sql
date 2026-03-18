-- Script para verificar contribuições do usuário rubensbs@gmail.com

-- Buscar usuário
SELECT id, email, empresa_id, tipo_usuario 
FROM usuarios 
WHERE email = 'rubensbs@gmail.com';

-- Buscar TODAS as contribuições do usuário (substitua o ID do usuário)
SELECT 
    c.id,
    c.usuario_id,
    c.empresa_id,
    c.valor,
    c.status,
    c.data_pagamento,
    c.campanha_evento_id,
    u.email as usuario_email,
    u.empresa_id as usuario_empresa_id
FROM contribuicoes c
INNER JOIN usuarios u ON c.usuario_id = u.id
WHERE u.email = 'rubensbs@gmail.com'
ORDER BY c.data_pagamento DESC;

-- Total geral de todas as contribuições
SELECT 
    COUNT(*) as quantidade,
    SUM(c.valor) as total
FROM contribuicoes c
INNER JOIN usuarios u ON c.usuario_id = u.id
WHERE u.email = 'rubensbs@gmail.com';

-- Total por status
SELECT 
    c.status,
    COUNT(*) as quantidade,
    SUM(c.valor) as total
FROM contribuicoes c
INNER JOIN usuarios u ON c.usuario_id = u.id
WHERE u.email = 'rubensbs@gmail.com'
GROUP BY c.status;

-- Verificar se empresa_id está correto
SELECT 
    CASE 
        WHEN c.empresa_id IS NULL THEN 'NULL'
        ELSE CAST(c.empresa_id AS CHAR)
    END as empresa_id_contribuicao,
    CASE 
        WHEN u.empresa_id IS NULL THEN 'NULL'
        ELSE CAST(u.empresa_id AS CHAR)
    END as empresa_id_usuario,
    COUNT(*) as quantidade,
    SUM(c.valor) as total
FROM contribuicoes c
INNER JOIN usuarios u ON c.usuario_id = u.id
WHERE u.email = 'rubensbs@gmail.com'
GROUP BY c.empresa_id, u.empresa_id;



