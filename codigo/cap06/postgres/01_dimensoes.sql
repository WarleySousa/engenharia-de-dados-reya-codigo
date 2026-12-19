-- Cria o modelo dimensional da Loja Aurora a partir das tabelas que operam a loja.
-- Atenção: recria tudo do zero, inclusive o histórico de clientes.
SET client_encoding TO 'UTF8';
SET client_min_messages TO warning;

DROP TABLE IF EXISTS fato_itens, dim_data, dim_cliente, dim_produto;

CREATE TABLE dim_data (
    sk_data         integer PRIMARY KEY,          -- 20260315
    data            date    NOT NULL UNIQUE,
    ano             integer NOT NULL,
    mes             integer NOT NULL,
    nome_mes        text    NOT NULL,
    trimestre       integer NOT NULL,
    dia_da_semana   integer NOT NULL,             -- 1 = segunda
    fim_de_semana   boolean NOT NULL
);

INSERT INTO dim_data
SELECT to_char(d, 'YYYYMMDD')::int, d::date,
       EXTRACT(year FROM d)::int, EXTRACT(month FROM d)::int,
       (ARRAY['janeiro','fevereiro','março','abril','maio','junho',
              'julho','agosto','setembro','outubro','novembro','dezembro']
      )[EXTRACT(month FROM d)::int],
       EXTRACT(quarter FROM d)::int, EXTRACT(isodow FROM d)::int,
       EXTRACT(isodow FROM d) >= 6
FROM generate_series(DATE '2026-01-01', DATE '2026-06-30', INTERVAL '1 day') AS d;

CREATE TABLE dim_cliente (
    sk_cliente   integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_cliente   integer NOT NULL,                -- chave natural, vinda do sistema
    nome         text    NOT NULL,
    email        text    NOT NULL,
    cidade       text    NOT NULL,
    uf           char(2) NOT NULL,
    valido_de    date    NOT NULL,
    valido_ate   date    NOT NULL,
    atual        boolean NOT NULL
);

INSERT INTO dim_cliente (id_cliente, nome, email, cidade, uf, valido_de, valido_ate, atual)
SELECT id_cliente, nome, email, COALESCE(cidade, 'não informada'), uf,
       criado_em, DATE '9999-12-31', true
FROM clientes;

CREATE TABLE dim_produto (
    sk_produto   integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_produto   integer NOT NULL UNIQUE,
    nome         text    NOT NULL,
    categoria    text    NOT NULL,
    preco_lista  numeric(10,2) NOT NULL
);

INSERT INTO dim_produto (id_produto, nome, categoria, preco_lista)
SELECT id_produto, nome, categoria, preco FROM produtos;

-- Grão da fato: uma linha por item de pedido.
CREATE TABLE fato_itens (
    sk_data         integer NOT NULL REFERENCES dim_data,
    sk_cliente      integer NOT NULL REFERENCES dim_cliente,
    sk_produto      integer NOT NULL REFERENCES dim_produto,
    id_pedido       integer NOT NULL,             -- dimensão degenerada
    status_pedido   text    NOT NULL,
    quantidade      integer NOT NULL,
    preco_unitario  numeric(10,2) NOT NULL,
    valor           numeric(12,2) NOT NULL,
    PRIMARY KEY (id_pedido, sk_produto)
);
