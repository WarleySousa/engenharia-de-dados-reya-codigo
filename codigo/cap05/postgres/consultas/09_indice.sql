EXPLAIN SELECT * FROM pedidos WHERE id_cliente = 10;

CREATE INDEX idx_pedidos_cliente ON pedidos (id_cliente);

EXPLAIN SELECT * FROM pedidos WHERE id_cliente = 10;

DROP INDEX idx_pedidos_cliente;
