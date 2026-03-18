USE erp_sindicato;

-- Adicionar campos para nomes personalizados dos botões de contribuições
-- Verificar se as colunas já existem antes de adicionar
SET @dbname = DATABASE();
SET @tablename = 'empresa';
SET @columnname1 = 'nome_botao_contribuicoes';
SET @columnname2 = 'nome_botao_minhas_contribuicoes';

SET @preparedStatement = (SELECT IF(
  (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS 
   WHERE TABLE_SCHEMA=@dbname 
   AND TABLE_NAME=@tablename 
   AND COLUMN_NAME=@columnname1) > 0,
  'SELECT 1',
  CONCAT('ALTER TABLE ', @tablename, ' ADD COLUMN ', @columnname1, ' VARCHAR(50) NULL DEFAULT "Contribuições"')
));
PREPARE alterIfNotExists FROM @preparedStatement;
EXECUTE alterIfNotExists;
DEALLOCATE PREPARE alterIfNotExists;

SET @preparedStatement = (SELECT IF(
  (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS 
   WHERE TABLE_SCHEMA=@dbname 
   AND TABLE_NAME=@tablename 
   AND COLUMN_NAME=@columnname2) > 0,
  'SELECT 1',
  CONCAT('ALTER TABLE ', @tablename, ' ADD COLUMN ', @columnname2, ' VARCHAR(50) NULL DEFAULT "Minhas Contribuições"')
));
PREPARE alterIfNotExists FROM @preparedStatement;
EXECUTE alterIfNotExists;
DEALLOCATE PREPARE alterIfNotExists;

-- Atualizar valores padrão se forem NULL
UPDATE empresa 
SET nome_botao_contribuicoes = 'Contribuições' 
WHERE nome_botao_contribuicoes IS NULL;

UPDATE empresa 
SET nome_botao_minhas_contribuicoes = 'Minhas Contribuições' 
WHERE nome_botao_minhas_contribuicoes IS NULL;

SELECT 'Migration concluída: Campos nome_botao_contribuicoes e nome_botao_minhas_contribuicoes adicionados com sucesso!' AS resultado;
