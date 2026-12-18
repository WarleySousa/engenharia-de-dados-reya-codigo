-- 1. Vendas por categoria
SELECT pr.categoria,
       SUM(i.quantidade * i.preco_unitario) AS total_vendido
FROM loja.itens_pedido AS i
JOIN loja.pedidos  AS pe ON pe.id_pedido  = i.id_pedido
JOIN loja.produtos AS pr ON pr.id_produto = i.id_produto
WHERE pe.status = 'pago'
GROUP BY pr.categoria
ORDER BY total_vendido DESC;
