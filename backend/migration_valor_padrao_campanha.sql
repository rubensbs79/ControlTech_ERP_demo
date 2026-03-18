-- Migration: Adicionar campo valor_padrao à tabela campanhas_eventos

USE erp_sindicato;

-- Adicionar coluna valor_padrao (DECIMAL para valores monetários)
ALTER TABLE campanhas_eventos
ADD COLUMN valor_padrao DECIMAL(10, 2) NULL DEFAULT NULL;

-- Comentário na coluna para documentação
ALTER TABLE campanhas_eventos
MODIFY COLUMN valor_padrao DECIMAL(10, 2) NULL DEFAULT NULL 
COMMENT 'Valor padrão de contribuição para esta campanha/evento';

SELECT 'Migration de valor_padrao para campanhas_eventos concluída com sucesso!' AS resultado;



