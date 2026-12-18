SELECT status, COUNT(*) AS pedidos
FROM pedidos
GROUP BY status
ORDER BY pedidos DESC;
