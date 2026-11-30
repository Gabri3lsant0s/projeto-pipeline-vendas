# Pipeline de Dados de Vendas (Python + SQL)

Projeto de engenharia de dados que constrói um pipeline completo, do dado bruto
até um modelo dimensional pronto para análise, com arquitetura em camadas
(bronze, silver e gold), checagens de qualidade e consultas analíticas.

> **Os dados são sintéticos.** Eles são gerados por `src/gerar_dados.py`, com
> problemas de qualidade inseridos de propósito (duplicados, nulos, valores
> inválidos e textos inconsistentes) para demonstrar o tratamento de dados.

## Objetivo

Praticar e demonstrar os fundamentos de engenharia de dados: extração,
limpeza, modelagem, validação e consumo de dados, usando Python (pandas),
SQL e Git.

## Arquitetura

```
CSV bruto
   │  extract()
   ▼
BRONZE ........ dado bruto, idêntico à origem
   │  transform_silver()   (Python / pandas)
   ▼
SILVER ........ dado limpo e padronizado (+ tabela de rejeitados)
   │  build_gold()         (SQL, dentro do banco)
   ▼
GOLD .......... modelo estrela: fato_vendas + 4 dimensões
   │  validate()
   ▼
Checagens de qualidade ──► relatorio.py (consultas analíticas)
```

A função `main()` em `src/pipeline.py` orquestra tudo na ordem correta.

| Camada | Tabelas | Feito com | Conceito |
|---|---|---|---|
| Bronze | `bronze_vendas` | Python | Dado bruto preservado, para reprocessar sem buscar de novo |
| Silver | `silver_vendas`, `silver_rejeitados` | Python (pandas) | Limpeza, padronização e quarentena de registros inválidos |
| Gold | `fato_vendas`, `dim_cliente`, `dim_produto`, `dim_cidade`, `dim_data` | SQL | Modelo dimensional (star schema) |

A limpeza (bronze → silver) é feita em Python, no estilo **ETL**. A modelagem
(silver → gold) roda em SQL dentro do banco, no estilo **ELT**.

## Modelo de dados (star schema)

```
 dim_cliente      dim_produto
        \            /
         \          /
         fato_vendas
         /          \
        /            \
  dim_cidade       dim_data
```

| Tabela | Papel | Principais colunas |
|---|---|---|
| `fato_vendas` | Eventos mensuráveis (cada venda) | `id_pedido`, `data_pedido`, `sk_cliente`, `sk_produto`, `sk_cidade`, `quantidade`, `preco_unitario`, `valor_total` |
| `dim_cliente` | Quem comprou | `sk_cliente`, `nome_cliente` |
| `dim_produto` | O que foi vendido | `sk_produto`, `produto`, `categoria` |
| `dim_cidade` | Onde | `sk_cidade`, `cidade` |
| `dim_data` | Quando | `data`, `ano`, `mes`, `trimestre` |

As colunas `sk_` são chaves substitutas (*surrogate keys*), números criados
pelo pipeline para identificar cada registro das dimensões.

## Estrutura do projeto

```
projeto-pipeline-vendas/
├── data/
│   └── raw/
│       └── vendas_brutas.csv      # origem (gerada pelo script)
├── sql/
│   ├── gold_01_dimensoes.sql      # cria as dimensões
│   ├── gold_02_fato.sql           # cria a tabela fato
│   └── consultas.sql              # consultas analíticas
├── src/
│   ├── gerar_dados.py             # gera o CSV com defeitos de propósito
│   ├── pipeline.py                # extract, bronze, silver, gold, validação
│   └── relatorio.py               # executa as consultas e mostra o resultado
├── .gitignore
├── requirements.txt
└── README.md
```

O banco `data/warehouse.db` é gerado ao rodar o pipeline e não é versionado.

## O que cada etapa faz

| Etapa | Função | O que faz |
|---|---|---|
| Fonte | `gerar_dados.py` | Gera 2.000 pedidos e injeta defeitos de qualidade |
| Extract | `extract()` | Lê o CSV sem alterar nada |
| Bronze | `load_bronze()` | Grava o dado bruto no banco |
| Silver | `transform_silver()` | Remove duplicados, trata nulos, padroniza textos, converte tipos e calcula `valor_total` |
| Gold | `build_gold()` | Executa os arquivos `sql/gold_*.sql` em ordem e cria o modelo estrela |
| Qualidade | `validate()` | Confere se o resultado está correto (5 checagens) |
| Orquestração | `main()` | Chama as etapas na sequência certa |
| Consumo | `relatorio.py` | Responde perguntas de negócio com a camada gold |

## Qualidade de dados

### Defeitos inseridos e como são tratados

| Defeito | Tratamento |
|---|---|
| Pedidos duplicados | Removidos pela chave de negócio `id_pedido` |
| Quantidade nula ou menor ou igual a zero | Enviada para `silver_rejeitados` (quarentena), e não descartada |
| Nomes em maiúsculas e com espaços sobrando | Padronizados com `strip()` e `title()` |
| Cidade escrita como `sao paulo` | Corrigida para `São Paulo` |
| Cidade nula | Preenchida com `Não informada`, mantendo o pedido na análise |
| Data em texto `dd/mm/aaaa` | Convertida para `aaaa-mm-dd` |

### Balanço da silver (com a semente padrão do gerador)

```
2.050 linhas na entrada
  − 50 duplicados
  − 30 rejeitados (quantidade inválida)
  = 1.970 linhas válidas
```

### Checagens automáticas

Cada checagem é uma consulta que deve retornar 0. Se alguma falhar, o pipeline
é interrompido com um erro.

1. A silver não tem pedidos duplicados
2. A silver não tem quantidade inválida
3. A silver não tem cidade nula
4. A fato tem o mesmo número de linhas da silver
5. A fato tem a mesma receita total da silver

As duas últimas (reconciliação) detectam perda ou duplicação silenciosa de
dados em um `JOIN`.

## Como rodar

Requisitos: Python 3.10 ou superior e Git.

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac e Linux

# 2. Instalar as dependências
pip install -r requirements.txt

# 3. Gerar os dados de origem
python src/gerar_dados.py

# 4. Executar o pipeline
python src/pipeline.py

# 5. Ver as consultas analíticas
python src/relatorio.py
```

Execute os comandos a partir da **raiz do projeto**. O pipeline pode rodar
várias vezes: o resultado é sempre o mesmo (idempotência).

## Consultas analíticas

O arquivo `sql/consultas.sql` responde a três perguntas:

1. **Receita e número de pedidos por categoria** (`JOIN` e `GROUP BY`)
2. **Receita mensal e variação em relação ao mês anterior** (CTE e `LAG`)
3. **Os 3 produtos que mais faturam em cada cidade** (`RANK` com `PARTITION BY`)

Exemplo de saída da consulta 1:

| categoria | receita | pedidos |
|---|---|---|
| Informática | 3.055.250,00 | 818 |
| Móveis | 1.290.900,00 | 567 |
| Áudio | 495.850,00 | 585 |

## Decisões de projeto

- **Dados brutos preservados na bronze:** permite reprocessar sem buscar o dado de novo.
- **Quarentena em vez de descarte:** registros inválidos ficam rastreáveis.
- **Idempotência:** as tabelas são recriadas a cada execução (`replace` e `DROP TABLE IF EXISTS`), sem duplicar dados.
- **SQL em arquivos separados:** a modelagem fica versionada, legível e independente do Python.
- **SQLite:** não exige instalação. O SQL é quase todo portátil para PostgreSQL (a principal diferença está em funções de data, como `strftime`, que vira `EXTRACT`).
- **Logs:** cada etapa registra o que fez, para facilitar a investigação de falhas.

## Conceitos aplicados

ETL e ELT, arquitetura em camadas (bronze, silver e gold), modelagem
dimensional (star schema), chaves substitutas, qualidade e reconciliação de
dados, idempotência, funções de janela e CTEs em SQL, logging e versionamento
com Git.

## Limitações

- Dados sintéticos e de pequeno volume (cerca de 2 mil linhas)
- Uma única fonte de dados (CSV)
- Carga completa a cada execução, sem carga incremental
- Execução manual, sem agendamento
- Sem testes automatizados

## Próximos passos

- [ ] Trocar o SQLite por PostgreSQL
- [ ] Usar uma base de dados pública real
- [ ] Escrever testes automatizados com `pytest`
- [ ] Implementar carga incremental
- [ ] Salvar a camada gold em Parquet
- [ ] Agendar a execução (cron, GitHub Actions ou Airflow)
- [ ] Levar o pipeline para a nuvem (Cloud Storage e BigQuery)

## Autor

**Gabriel Sá**, estudante de Sistemas de Informação (Impacta).
GitHub: [Gabri3lsant0s](https://github.com/Gabri3lsant0s)