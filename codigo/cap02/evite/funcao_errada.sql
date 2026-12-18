-- Resposta ilustrativa de uma IA: MONTH() existe no MySQL e no SQL Server.
SELECT MONTH(data_pedido) AS mes, COUNT(*) AS pedidos
FROM pedidos
GROUP BY 1;
