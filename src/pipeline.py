import logging
import sqlite3
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
CSV_BRUTO = RAIZ / "data" / "raw" / "vendas_brutas.csv"
BANCO = RAIZ / "data" / "warehouse.db"
SQL_DIR = RAIZ / "sql"

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
log = logging.getLogger(__name__)

def extract(caminho):
    """EXTRACT: Lê o dado da origem sem alterar nada."""
    log.info("Extraindo %s", caminho.name)
    df = pd.read_csv(caminho)
    log.info("%d linhas extraídas", len(df))

def load_bronze(df, conn):
    """BRONZE: Guarda o dado bruto, exatamente como chegou."""
    df.to_sql("bronze_vendas", conn, if_exists="replace", index=False)
    log.info("Bronze carregada: %d linhas", len(df))