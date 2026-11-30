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
    return df

def load_bronze(df, conn):
    """BRONZE: Guarda o dado bruto, exatamente como chegou."""
    df.to_sql("bronze_vendas", conn, if_exists="replace", index=False)
    log.info("Bronze carregada: %d linhas", len(df))

def transform_silver(conn):
    """SILVER: Limpa e padroniza o dado bruto."""
    df = pd.read_sql("SELECT * FROM bronze_vendas", conn)
    entrada = len(df)

    # 1. Duplicados: id_pedido é a chave de negócio
    df = df.drop_duplicates(subset="id_pedido")
    removidos_dup = entrada - len(df)

    # 2. Quantidade inválida (nula ou <= 0): vai para a quarentena
    invalidos = df[df["quantidade"].isna() | (df["quantidade"] <= 0)]
    df = df.drop(invalidos.index)
    invalidos.to_sql("silver_rejeitados", conn, if_exists="replace", index=False)

    # 3. Padronização de texto
    df["cliente"] = df["cliente"].str.strip().str.title()
    df["cidade"] = df["cidade"].str.strip().replace({"sao paulo": "São Paulo"})

    # 4. Nulos tratados com um valor explícito
    df["cidade"] = df["cidade"].fillna("Não informada")

    # 5. Tipos corretos
    df["quantidade"] = df["quantidade"].astype(int)
    df["data_pedido"] = pd.to_datetime(
        df["data_pedido"], format="%d/%m/%Y"
    ).dt.strftime("%d/%m/%Y")

    # 6. Coluna calculada
    df["valor_total"] = (df["quantidade"] * df["preco_unitario"]).round(2)

    df.to_sql("silver_vendas", conn, if_exists="replace", index=False)
    log.info("Silver: %d entrada | %d duplicados | %d rejeitados | %d válidos",
             entrada, removidos_dup, len(invalidos), len(df))

def build_gold(conn):
    """GOLD: Modelo dimensional (estrela), construído um SQL no próprio banco."""
    for arquivo in sorted(SQL_DIR.glob("gold_*.sql")):
        log.info("Executando %s", arquivo.name)
        conn.executescript(arquivo.read_text(encoding="utf-8"))
    total = conn.execute("SELECT COUNT(*) FROM fato_vendas").fetchone()[0]
    log.info("Gold construída: %d linhas na fato_vendas", total)

def validate(conn):
    """Checagens de qualidade: cada consulta deve retornar 0."""
    verificacoes = {
        "silver sem pedidos duplicados":
            "SELECT COUNT(*) - COUNT(DISTINCT id_pedido) FROM silver_vendas",
        "silver sem quantidade inválida":
             "SELECT COUNT(*) FROM silver_vendas WHERE quantidade <= 0",
        "silver sem cidade nula":
             "SELECT COUNT(*) FROM silver_vendas WHERE cidade IS NULL",
        "fato tem as mesmas linhas da silver":
             "SELECT (SELECT COUNT(*) FROM silver_vendas) - (SELECT COUNT(*) FROM fato_vendas)",
        "fato tem a mesma receita da silver":
             "SELECT ROUND((SELECT SUM(VALOR_TOTAL) FROM silver_vendas) - (SELECT SUM(valor_total) FROM fato_vendas), 2)",    
    }
    falhas = 0
    for nome, consulta in verificacoes.items():
        resultado = conn.execute(consulta).fetchone()[0]
        if resultado == 0:
            log.info("OK  | %s", nome)
        else: 
            log.error("FALHA | %s (diferença: %s)",  nome, resultado)
            falhas += 1
    if falhas:
        raise ValueError(f"{falhas} checagem(ns) de qualidade falharam")

def main():
    """Orquestra o pepiline na ordem correta."""
    BANCO.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(BANCO)
    try:
        df = extract(CSV_BRUTO)
        load_bronze(df, conn)
        transform_silver(conn)
        build_gold(conn)
        validate(conn)
        log.info("Pipeline concluído com sucesso")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
