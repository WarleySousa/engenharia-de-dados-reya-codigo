-- 2. Vendas por mês (DATE_TRUNC recebe a data primeiro e a unidade depois)
SELECT DATE_TRUNC(DATE(pe.data_pedido), MONTH) AS mes,
       SUM(i.quantidade * i.preco_unitario) AS total
FROM loja.pedidos AS pe
JOIN loja.itens_pedido AS i ON i.id_pedido = pe.id_pedido
WHERE pe.status = 'pago'
GROUP BY mes
ORDER BY mes;
