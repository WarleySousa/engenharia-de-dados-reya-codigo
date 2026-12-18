SELECT status, COUNT(*) AS pedidos
FROM silver.pedidos
GROUP BY status
ORDER BY pedidos DESC;
