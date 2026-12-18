-- Resposta a um pedido vago: soma também os pedidos cancelados e pendentes.
SELECT pr.categoria, SUM(i.quantidade * i.preco_unitario) AS total_vendido
FROM itens_pedido AS i
JOIN produtos AS pr ON pr.id_produto = i.id_produto
GROUP BY pr.categoria
ORDER BY total_vendido DESC;
