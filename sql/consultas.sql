-- 1. Receita e número de pedidos por categoria
SELECT p.categoria,
       ROUND(SUM(f.valor_total), 2) AS receita,
       COUNT(*) AS pedidos
FROM fato_vendas f   
JOIN dim_produto p ON p.sk_produto = f.sk_produto
GROUP BY p.categoria
ORDER BY receita DESC;

-- 2. Receita mensal e varição em relação ao mês anterior
WITH mensal AS (
    SELECT d.ano, d.mes, SUM(f.valor_total) AS receita
    FROM fato_vendas f  
    JOIN dim_data d ON d.data = f.data_pedido
    GROUP BY d.ano, d.mes
)
SELECT ano, mes,
       ROUND(receita, 2) AS receita,
       ROUND(receita - LAG(receita) OVER (ORDER BY ano, mes), 2) AS variacao
FROM mensal
ORDER BY ano, mes;

-- 3. Top 3 produtos por cidade
WITH vendas AS (
    SELECT ci.cidade, p.produto, SUM(f.valor_total) AS receita
    FROM fato_vendas f  
    JOIN dim_cidade ci ON ci.sk_cidade = f.sk_cidade
    JOIN dim_produto p ON p.sk_produto = f.sk_produto
    GROUP BY ci.cidade, p.produto    
),
ranking AS (
    SELECT *,
           RANK() OVER (PARTITION BY cidade ORDER BY receita DESC) AS posicao
    FROM vendas
)
SELECT cidade, produto, ROUND(receita, 2) AS receita, posicao
FROM ranking
WHERE posicao <= 3
ORDER BY cidade, posicao;