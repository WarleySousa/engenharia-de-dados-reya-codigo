SELECT id_cliente, COUNT(*) AS versoes
FROM dim_cliente
GROUP BY id_cliente
HAVING COUNT(*) > 1;
