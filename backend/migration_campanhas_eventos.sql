USE erp_sindicato;

-- Criar tabela de campanhas/eventos
CREATE TABLE IF NOT EXISTS campanhas_eventos (
  id INT PRIMARY KEY AUTO_INCREMENT,
  nome VARCHAR(255) NOT NULL,
  descricao TEXT,
  data_inicio DATE NOT NULL,
  data_fim DATE NULL,
  status ENUM('ativa', 'encerrada') DEFAULT 'ativa',
  empresa_id INT NOT NULL,
  is_padrao BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE,
  INDEX idx_campanhas_empresa (empresa_id),
  INDEX idx_campanhas_status (status),
  INDEX idx_campanhas_padrao (is_padrao),
  UNIQUE KEY uk_campanha_padrao_empresa (empresa_id, is_padrao)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Adicionar campo campanha_evento_id em contribuicoes
ALTER TABLE contribuicoes 
ADD COLUMN campanha_evento_id INT NULL,
ADD INDEX idx_contribuicoes_campanha (campanha_evento_id),
ADD CONSTRAINT fk_contribuicoes_campanha 
  FOREIGN KEY (campanha_evento_id) 
  REFERENCES campanhas_eventos(id) 
  ON DELETE SET NULL;

-- Criar campanha padrão para cada empresa existente
INSERT INTO campanhas_eventos 
  (nome, descricao, data_inicio, status, empresa_id, is_padrao)
SELECT 
  'Campanha Padrão',
  'Campanha padrão para contribuições gerais e históricas',
  '2000-01-01',
  'ativa',
  id,
  TRUE
FROM empresa
WHERE NOT EXISTS (
  SELECT 1 FROM campanhas_eventos ce 
  WHERE ce.empresa_id = empresa.id AND ce.is_padrao = TRUE
);

-- Vincular todas as contribuições existentes à campanha padrão de sua empresa
UPDATE contribuicoes c
INNER JOIN campanhas_eventos ce ON ce.empresa_id = c.empresa_id AND ce.is_padrao = TRUE
SET c.campanha_evento_id = ce.id
WHERE c.campanha_evento_id IS NULL;

-- Verificar se todas as contribuições têm campanha
SELECT 
  COUNT(*) as total_sem_campanha
FROM contribuicoes 
WHERE campanha_evento_id IS NULL;

SELECT 'Migration de campanhas/eventos concluída com sucesso!' AS resultado;





