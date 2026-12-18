-- Cria as tabelas da Loja Aurora. Pode rodar quantas vezes quiser.
SET client_encoding TO 'UTF8';
SET client_min_messages TO warning;

DROP TABLE IF EXISTS itens_pedido, pedidos, produtos, clientes;

CREATE TABLE clientes (
    id_cliente  integer PRIMARY KEY,
    nome        text    NOT NULL,
    email       text    NOT NULL UNIQUE,
    cidade      text,
    uf          char(2) NOT NULL,
    criado_em   date    NOT NULL
);

CREATE TABLE produtos (
    id_produto  integer PRIMARY KEY,
    nome        text    NOT NULL,
    categoria   text    NOT NULL,
    preco       numeric(10,2) NOT NULL CHECK (preco > 0)
);

CREATE TABLE pedidos (
    id_pedido   integer PRIMARY KEY,
    id_cliente  integer NOT NULL REFERENCES clientes,
    data_pedido timestamp NOT NULL,
    status      text    NOT NULL CHECK (status IN ('pago', 'cancelado', 'pendente'))
);

CREATE TABLE itens_pedido (
    id_pedido      integer NOT NULL REFERENCES pedidos,
    id_produto     integer NOT NULL REFERENCES produtos,
    quantidade     integer NOT NULL CHECK (quantidade > 0),
    preco_unitario numeric(10,2) NOT NULL CHECK (preco_unitario > 0),
    PRIMARY KEY (id_pedido, id_produto)
);
