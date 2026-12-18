WITH por_produto AS (
    SELECT pr.categoria, pr.nome, SUM(i.quantidade) AS unidades
    FROM itens_pedido AS i
    JOIN pedidos  AS pe ON pe.id_pedido  = i.id_pedido
    JOIN produtos AS pr ON pr.id_produto = i.id_produto
    WHERE pe.status = 'pago'
    GROUP BY pr.categoria, pr.nome
),
ranking AS (
    SELECT categoria, nome, unidades,
           ROW_NUMBER() OVER (PARTITION BY categoria
                              ORDER BY unidades DESC, nome) AS posicao
    FROM por_produto
)
SELECT categoria, posicao, nome, unidades
FROM ranking
WHERE posicao <= 2
ORDER BY categoria, posicao;
