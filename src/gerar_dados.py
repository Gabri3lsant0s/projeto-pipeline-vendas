import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(42) # MEsma "aleatoridade" sempre: o projeto é reprodutível

CLIENTES = ["Ana Souza", "Bruno Lima", "Carla Mendes", "Diego Santos", "Elisa Costa", "Fábio Costa", "Gustavo Rocha", "Helena Martins", "Igor Oliveira", "Juliana Almeida"]
CIDADES = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Brasília", "Salvador", "Fortaleza", "Curitiba", "Recife", "Manaus", "Natal"]

PRODUTOS = {
    "Notebook": ("Informática", 3500.00),
    "Mouse": ("Informática", 80.00),
    "Teclado": ("Informática", 150.00),
    "Cadeira Gamer": ("Móveis", 900.00),
    "Mesa": ("Móveis", 600.00),
    "Fone": ("Áudio", 200.00),
    "Caixa de Som": ("Áudio", 350.00),
}

inicio = date(2025, 1, 1)
linhas = []
for i in range(1, 2001):
    produto = random.choice(list(PRODUTOS.keys()))
    categoria, preco = PRODUTOS[produto]
    data_pedido = inicio + timedelta(days=random.randint(0, 364))
    linhas.append({
        "id_pedido": i,
        "cliente": random.choice(CLIENTES),
        "cidade": random.choice(CIDADES),
        "produto": produto,
        "categoria": categoria,
        "preco_unitario": preco,
        "quantidade": random.randint(1, 5),
        "data_pedido": data_pedido.strftime("%d/%m/%Y")
    })

df = pd.DataFrame(linhas)
# Cria o diretório data se não existir

# --- injetando "Sujeira" de propósito para testar a robustez do pipeline ---
df.loc[df.sample(40, random_state=1).index, "cidade"] = None                             # Nulos
df.loc[df.sample(20, random_state=2).index, "quantidade"] = None                         # Nulos
df.loc[df.sample(10, random_state=3).index, "quantidade"] = -1                           # Valadores Inválidos
idx = df.sample(60, random_state=4).index                                                # Texto inconsistente
df.loc[idx, "cliente"] = df.loc[idx, "cliente"].str.upper().map(lambda x: f"{x}")        # Maiúsculas
df.loc[df.sample(30, random_state=5).index, "cidade"] = "sao paulo"                      # Grafia Inconsistente

df = pd.concat([df, df.sample(50, random_state=5)], ignore_index=True)                   # Duplicados
df = df.sample(frac=1, random_state=6).reset_index(drop=True)                            # Embaralha as linhas

destino = Path(__file__).resolve().parent.parent / "data" / "raw"
destino.mkdir(parents=True, exist_ok=True)
df.to_csv(destino / "vendas_brutas.csv", index=False)
print(f"{len(df)} linhas de dados brutos geradas em {destino / 'vendas_brutas.csv'}")