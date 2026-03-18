-- Migration: Adicionar campo tempo_sessao_minutos na tabela configuracao_sistema
-- Data: 2024

USE erp_sindicato;

-- Adicionar coluna tempo_sessao_minutos (default 5 minutos)
ALTER TABLE configuracao_sistema 
ADD COLUMN IF NOT EXISTS tempo_sessao_minutos INT NOT NULL DEFAULT 5;

-- Atualizar registros existentes para ter o valor padrão
UPDATE configuracao_sistema 
SET tempo_sessao_minutos = 5 
WHERE tempo_sessao_minutos IS NULL OR tempo_sessao_minutos = 0;


