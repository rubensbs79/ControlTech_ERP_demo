USE erp_sindicato;

CREATE TABLE IF NOT EXISTS logs_alteracao (
  id INT PRIMARY KEY AUTO_INCREMENT,
  tipo_registro VARCHAR(50) NOT NULL,
  registro_id INT NOT NULL,
  alterado_por INT NULL,
  campo_alterado VARCHAR(100) NOT NULL,
  valor_anterior TEXT NULL,
  valor_novo TEXT NULL,
  valor_anterior_label VARCHAR(500) NULL,
  valor_novo_label VARCHAR(500) NULL,
  motivo TEXT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (alterado_por) REFERENCES usuarios(id) ON DELETE SET NULL,
  INDEX idx_logs_alteracao_tipo_registro (tipo_registro),
  INDEX idx_logs_alteracao_registro (tipo_registro, registro_id),
  INDEX idx_logs_alteracao_alterado_por (alterado_por),
  INDEX idx_logs_alteracao_created_at (created_at)
);

SELECT 'Migration de logs_alteracao concluída com sucesso!' AS resultado;





