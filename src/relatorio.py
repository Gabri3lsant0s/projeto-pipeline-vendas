import sqlite3

import pandas as pd

from pipeline import BANCO, SQL_DIR

pd.set_option("display.width", 120)

texto = (SQL_DIR / "consultas.sql").read_text(encoding="utf-8")
consultas = [c.strip() for c in texto.split(";") if c.strip()]

conn = sqlite3.connect(BANCO)
for i, consulta in enumerate(consultas, start=1):
    print(f"\n=== Consulta {i} ===")
    print(pd.read_sql(consulta, conn).to_string(index=False))
conn.close()