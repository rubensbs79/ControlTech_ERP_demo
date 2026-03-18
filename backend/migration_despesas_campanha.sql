-- Migration: Adicionar campanha_evento_id à tabela despesas

-- Adicionar coluna campanha_evento_id
ALTER TABLE despesas
ADD COLUMN campanha_evento_id INT NULL,
ADD INDEX idx_despesas_campanha (campanha_evento_id),
ADD CONSTRAINT fk_despesas_campanha
  FOREIGN KEY (campanha_evento_id)
  REFERENCES campanhas_eventos(id)
  ON DELETE SET NULL;

-- Vincular despesas existentes à Campanha Padrão de cada empresa
UPDATE despesas d
INNER JOIN campanhas_eventos ce ON ce.empresa_id = d.empresa_id AND ce.is_padrao = TRUE
SET d.campanha_evento_id = ce.id
WHERE d.campanha_evento_id IS NULL;

-- Para despesas sem empresa_id (compatibilidade), vincular à Campanha Padrão da empresa 1
UPDATE despesas d
INNER JOIN campanhas_eventos ce ON ce.empresa_id = 1 AND ce.is_padrao = TRUE
SET d.campanha_evento_id = ce.id
WHERE d.campanha_evento_id IS NULL AND (d.empresa_id IS NULL OR d.empresa_id = 1);

SELECT 'Migration de campanha_evento_id para despesas concluída com sucesso!' AS resultado;




