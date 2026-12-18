-- Gold: pronto para o negócio. Só pedidos pagos contam como venda.
CREATE SCHEMA IF NOT EXISTS gold;

CREATE OR REPLACE TABLE gold.vendas_mensais AS
SELECT DATE_TRUNC(DATE(p.data_pedido), MONTH) AS mes,
       SUM(i.quantidade * i.preco_unitario) AS total,
       COUNT(DISTINCT p.id_pedido) AS pedidos
FROM silver.pedidos AS p
JOIN silver.itens_pedido AS i USING (id_pedido)
WHERE p.status = 'pago'
GROUP BY mes;
