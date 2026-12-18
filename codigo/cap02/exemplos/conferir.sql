-- A soma dos meses tem de ser igual ao total geral.
WITH por_mes AS (
    SELECT EXTRACT(MONTH FROM pe.data_pedido) AS mes,
           SUM(i.quantidade * i.preco_unitario) AS total
    FROM pedidos AS pe
    JOIN itens_pedido AS i ON i.id_pedido = pe.id_pedido
    WHERE pe.status = 'pago'
    GROUP BY 1
)
SELECT (SELECT SUM(total) FROM por_mes) =
       (SELECT SUM(i.quantidade * i.preco_unitario)
        FROM pedidos AS pe JOIN itens_pedido AS i ON i.id_pedido = pe.id_pedido
        WHERE pe.status = 'pago') AS soma_confere;
