CREATE SCHEMA IF NOT EXISTS stg;
DROP TABLE IF EXISTS stg.vendas;
CREATE TABLE stg.vendas (
    id_pedido       text,
    data_pedido     text,
    cliente_email   text,
    cidade          text,
    status          text,
    id_produto      text,
    quantidade      text,
    preco_unitario  text
);
