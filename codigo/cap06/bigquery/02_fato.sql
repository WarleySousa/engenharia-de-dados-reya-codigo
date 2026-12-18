-- Grão da fato: uma linha por item de pedido.
CREATE OR REPLACE TABLE estrela.fato_itens AS
SELECT CAST(FORMAT_DATE('%Y%m%d', DATE(p.data_pedido)) AS INT64) AS sk_data,
       c.sk_cliente,
       d.sk_produto,
       i.id_pedido,
       p.status AS status_pedido,
       i.quantidade,
       i.preco_unitario,
       i.quantidade * i.preco_unitario AS valor
FROM loja.itens_pedido AS i
JOIN loja.pedidos AS p ON p.id_pedido = i.id_pedido
JOIN estrela.dim_cliente AS c ON c.id_cliente = p.id_cliente
                             AND DATE(p.data_pedido) BETWEEN c.valido_de AND c.valido_ate
JOIN estrela.dim_produto AS d ON d.id_produto = i.id_produto;
