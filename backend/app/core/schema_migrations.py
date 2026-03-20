"""
Ajustes idempotentes de schema (MySQL). Evita 500 quando o deploy do código
antecede a execução manual do SQL (ex.: contribuicoes.conta_receber_id).
"""
import logging

from sqlalchemy import text

from app.core.database import engine

logger = logging.getLogger(__name__)


def ensure_contribuicao_conta_receber_column() -> None:
    """Garante coluna contribuicoes.conta_receber_id e FK para contas_receber."""
    try:
        with engine.connect() as conn:
            r = conn.execute(
                text(
                    """
                    SELECT COUNT(*) FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = DATABASE()
                      AND TABLE_NAME = 'contribuicoes'
                      AND COLUMN_NAME = 'conta_receber_id'
                    """
                )
            )
            exists = r.scalar()
        if exists and int(exists) > 0:
            return

        logger.info("Aplicando schema: contribuicoes.conta_receber_id")
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    ALTER TABLE contribuicoes
                    ADD COLUMN conta_receber_id INT NULL,
                    ADD INDEX idx_contribuicoes_conta_receber_id (conta_receber_id)
                    """
                )
            )
        try:
            with engine.begin() as conn:
                conn.execute(
                    text(
                        """
                        ALTER TABLE contribuicoes
                        ADD CONSTRAINT fk_contribuicoes_conta_receber
                        FOREIGN KEY (conta_receber_id) REFERENCES contas_receber(id) ON DELETE SET NULL
                        """
                    )
                )
        except Exception as e:
            logger.warning("FK fk_contribuicoes_conta_receber não criada (pode já existir ou tabela contas_receber ausente): %s", e)
    except Exception as e:
        logger.warning("ensure_contribuicao_conta_receber_column: %s", e)
