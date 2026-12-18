SELECT SUM(i.quantidade * i.preco_unitario) AS total_vendido
FROM itens_pedido AS i
JOIN pedidos AS pe ON pe.id_pedido = i.id_pedido
WHERE pe.status = 'pago';
