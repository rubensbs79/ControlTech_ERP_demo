SET @db_name = DATABASE();

SET @has_campanha := (
  SELECT COUNT(*) FROM information_schema.columns
  WHERE table_schema = @db_name AND table_name = 'contas_receber' AND column_name = 'campanha_evento_id'
);
SET @sql := IF(@has_campanha = 0,
  'ALTER TABLE contas_receber ADD COLUMN campanha_evento_id INT NULL AFTER cliente_usuario_id',
  'SELECT 1'
);
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

SET @has_encargos := (
  SELECT COUNT(*) FROM information_schema.columns
  WHERE table_schema = @db_name AND table_name = 'contas_receber' AND column_name = 'valor_encargos'
);
SET @sql := IF(@has_encargos = 0,
  'ALTER TABLE contas_receber ADD COLUMN valor_encargos DECIMAL(10,2) NOT NULL DEFAULT 0.00 AFTER valor_original',
  'SELECT 1'
);
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

SET @has_desconto := (
  SELECT COUNT(*) FROM information_schema.columns
  WHERE table_schema = @db_name AND table_name = 'contas_receber' AND column_name = 'valor_desconto'
);
SET @sql := IF(@has_desconto = 0,
  'ALTER TABLE contas_receber ADD COLUMN valor_desconto DECIMAL(10,2) NOT NULL DEFAULT 0.00 AFTER valor_encargos',
  'SELECT 1'
);
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

SET @has_valor_final := (
  SELECT COUNT(*) FROM information_schema.columns
  WHERE table_schema = @db_name AND table_name = 'contas_receber' AND column_name = 'valor_final'
);
SET @sql := IF(@has_valor_final = 0,
  'ALTER TABLE contas_receber ADD COLUMN valor_final DECIMAL(10,2) NULL AFTER valor_desconto',
  'SELECT 1'
);
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

UPDATE contas_receber
SET valor_final = IFNULL(valor_original, 0) + IFNULL(valor_encargos, 0) - IFNULL(valor_desconto, 0)
WHERE valor_final IS NULL;
