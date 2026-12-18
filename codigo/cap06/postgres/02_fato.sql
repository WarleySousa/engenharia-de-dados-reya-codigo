-- Monta a tabela fato. Pode rodar de novo: esvazia antes.
SET client_encoding TO 'UTF8';

BEGIN;
TRUNCATE fato_itens;

INSERT INTO fato_itens
SELECT to_char(p.data_pedido, 'YYYYMMDD')::int,
       c.sk_cliente,
       d.sk_produto,
       i.id_pedido,
       p.status,
       i.quantidade,
       i.preco_unitario,
       i.quantidade * i.preco_unitario
FROM itens_pedido AS i
JOIN pedidos     AS p ON p.id_pedido  = i.id_pedido
JOIN dim_cliente AS c ON c.id_cliente = p.id_cliente
                     AND p.data_pedido::date BETWEEN c.valido_de AND c.valido_ate
JOIN dim_produto AS d ON d.id_produto = i.id_produto;
COMMIT;

ANALYZE fato_itens;
