SELECT c.nome, SUM(i.quantidade * i.preco_unitario) AS total_pago
FROM clientes AS c
JOIN pedidos      AS p ON p.id_cliente = c.id_cliente
JOIN itens_pedido AS i ON i.id_pedido  = p.id_pedido
WHERE p.status = 'pago'
GROUP BY c.id_cliente, c.nome
ORDER BY total_pago DESC, c.nome
LIMIT 5;
