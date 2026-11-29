DROP TABLE IF EXISTS dim_cliente;
CREATE TABLE dim_cliente AS
SELECT ROW_NUMBER() OVER (ORDER BY cliente) AS sk_cliente,
       cliente AS nome_cliente
FROM (SELECT DISTINCT cliente FROM silver_vendas);

DROP TABLE IF EXISTS dim_produto;
CREATE TABLE dim_produto AS
SELECT ROW_NUMBER() OVER (ORDER BY produto) AS sk_produto,
       produto,
       categoria
FROM (SELECT DISTINCT produto, categoria FROM silver_vendas);

DROP TABLE IF EXISTS dim_cidade;
CREATE TABLE dim_cidade AS
SELECT ROW_NUMBER() OVER (ORDER BY cidade) AS sk_cidade,
       cidade
FROM (SELECT DISTINCT cidade FROM silver_vendas);

DROP TABLE IF EXISTS dim_data;
CREATE TABLE dim_data AS
SELECT DISTINCT
       data_pedido AS data,
       CAST(strftime('%Y', data_pedido)AS INTEGER) AS ano,
       CAST(strftime('%m', data_pedido)AS INTEGER) AS mes,
       (CAST(strftime('%d', data_pedido)AS INTEGER) + 2) / 3 AS trimestre
FROM silver_vendas; 