-- Script para renomear a tabela sindicato para empresa
-- Execute este script no MySQL

USE erp_sindicato;

-- Renomear a tabela
RENAME TABLE sindicato TO empresa;

-- Verificar se a renomeação foi bem-sucedida
SELECT 'Tabela renomeada com sucesso! Nova tabela: empresa' AS Status;


