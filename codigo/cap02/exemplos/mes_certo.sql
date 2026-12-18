SELECT EXTRACT(MONTH FROM data_pedido)::int AS mes, COUNT(*) AS pedidos
FROM pedidos
GROUP BY 1
ORDER BY 1;
