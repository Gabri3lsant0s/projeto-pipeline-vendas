DROP TABLE IF EXISTS fato_vendas;
CREATE TABLE fato_vendas AS
SELECT s.id_pedido,
       s.data_pedido,
       c.sk_cliente,
       p.sk_produto,
       ci.sk_cidade,
       s.quantidade,
       s.preco_unitario,
       s.valor_total
FROM silver_vendas s
JOIN dim_cliente c  ON c.nome_cliente = s.cliente
JOIN dim_produto p  ON p.produto      = s.produto
JOIN dim_cidade  ci ON ci.cidade      = s.cidade;