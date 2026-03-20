-- Vincula contribuição a uma parcela de contas a receber (mesmo cliente / mesma campanha na API)
ALTER TABLE contribuicoes
  ADD COLUMN conta_receber_id INT NULL,
  ADD INDEX idx_contribuicoes_conta_receber_id (conta_receber_id);

ALTER TABLE contribuicoes
  ADD CONSTRAINT fk_contribuicoes_conta_receber
  FOREIGN KEY (conta_receber_id) REFERENCES contas_receber(id) ON DELETE SET NULL;
