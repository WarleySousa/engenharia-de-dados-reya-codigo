-- ETL, passo 2: transformar na STG e carregar o data warehouse (DW).
-- O que é válido vai para dw.vendas; o que não é vai para dw.quarentena, com o motivo.
SET client_encoding TO 'UTF8';
SET client_min_messages TO warning;

CREATE SCHEMA IF NOT EXISTS dw;
DROP TABLE IF EXISTS dw.vendas_mensais, dw.vendas, dw.quarentena;

CREATE TEMP TABLE classificadas AS
WITH sem_repetidas AS (
    SELECT DISTINCT * FROM stg.vendas
)
SELECT *,
       -- no CSV o campo vazio entra como NULL; COALESCE trata os dois igual
       CASE
         WHEN COALESCE(id_pedido, '') !~ '^\d+$'
           OR COALESCE(id_produto, '') !~ '^\d+$'
              THEN 'identificador inválido'
         WHEN trim(COALESCE(cliente_email, '')) = ''
              THEN 'cliente ausente'
         WHEN COALESCE(quantidade, '') !~ '^-?\d+$'
              THEN 'quantidade inválida'
         WHEN quantidade::int <= 0
              THEN 'quantidade não positiva'
         WHEN replace(COALESCE(preco_unitario, ''), ',', '.')
              !~ '^\d+(\.\d+)?$'
              THEN 'preço inválido'
       END AS motivo
FROM sem_repetidas;

CREATE TABLE dw.quarentena AS
SELECT id_pedido, id_produto, cliente_email, quantidade, preco_unitario, motivo
FROM classificadas
WHERE motivo IS NOT NULL;

CREATE TABLE dw.vendas AS
SELECT id_pedido::int AS id_pedido,
       id_produto::int AS id_produto,
       CASE WHEN data_pedido LIKE '%/%'
            THEN TO_TIMESTAMP(data_pedido,
                              'DD/MM/YYYY HH24:MI:SS')::timestamp
            ELSE data_pedido::timestamp END AS data_pedido,
       lower(trim(cliente_email)) AS cliente_email,
       COALESCE(NULLIF(cidade, ''), 'não informada') AS cidade,
       status,
       quantidade::int AS quantidade,
       replace(preco_unitario, ',', '.')::numeric(10,2) AS preco_unitario,
       quantidade::int
         * replace(preco_unitario, ',', '.')::numeric(10,2) AS valor
FROM classificadas
WHERE motivo IS NULL;

CREATE TABLE dw.vendas_mensais AS
SELECT date_trunc('month', data_pedido)::date AS mes,
       SUM(valor) AS total,
       COUNT(DISTINCT id_pedido) AS pedidos
FROM dw.vendas
WHERE status = 'pago'
GROUP BY 1;
