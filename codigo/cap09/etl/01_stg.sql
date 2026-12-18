-- ETL, passo 1: copiar os arquivos para a staging (STG), sem mudar nada. Tudo vira texto.
-- Pode rodar de novo: a STG é esvaziada antes de cada carga.
SET client_encoding TO 'UTF8';
SET client_min_messages TO warning;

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

\copy stg.vendas FROM 'dados/vendas_sujas.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy stg.vendas FROM 'dados/vendas_novas.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
