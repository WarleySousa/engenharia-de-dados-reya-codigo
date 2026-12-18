-- 3. Dois produtos mais vendidos por categoria (QUALIFY filtra a função de janela)
SELECT pr.categoria, pr.nome, SUM(i.quantidade) AS unidades
FROM loja.itens_pedido AS i
JOIN loja.pedidos  AS pe ON pe.id_pedido  = i.id_pedido
JOIN loja.produtos AS pr ON pr.id_produto = i.id_produto
WHERE pe.status = 'pago'
GROUP BY pr.categoria, pr.nome
QUALIFY ROW_NUMBER() OVER (PARTITION BY pr.categoria
                           ORDER BY SUM(i.quantidade) DESC, pr.nome) <= 2
ORDER BY pr.categoria, unidades DESC;
