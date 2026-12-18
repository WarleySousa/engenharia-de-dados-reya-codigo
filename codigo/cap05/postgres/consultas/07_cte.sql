WITH vendas AS (
    SELECT date_trunc('month', pe.data_pedido)::date AS mes,
           i.quantidade * i.preco_unitario AS valor
    FROM pedidos AS pe
    JOIN itens_pedido AS i ON i.id_pedido = pe.id_pedido
    WHERE pe.status = 'pago'
)
SELECT mes, SUM(valor) AS total
FROM vendas
GROUP BY mes
ORDER BY mes;
