-- Silver: tipos de verdade e uma linha por chave. A bronze não é alterada.
CREATE SCHEMA IF NOT EXISTS silver;

CREATE OR REPLACE TABLE silver.clientes AS
SELECT CAST(id_cliente AS INT64) AS id_cliente,
       nome, email, NULLIF(cidade, '') AS cidade, uf,
       CAST(criado_em AS DATE) AS criado_em
FROM bronze.clientes
QUALIFY ROW_NUMBER() OVER (PARTITION BY id_cliente ORDER BY carregado_em DESC) = 1;

CREATE OR REPLACE TABLE silver.produtos AS
SELECT CAST(id_produto AS INT64) AS id_produto,
       nome, categoria, CAST(preco AS NUMERIC) AS preco
FROM bronze.produtos
QUALIFY ROW_NUMBER() OVER (PARTITION BY id_produto ORDER BY carregado_em DESC) = 1;

CREATE OR REPLACE TABLE silver.pedidos AS
SELECT CAST(id_pedido AS INT64) AS id_pedido,
       CAST(id_cliente AS INT64) AS id_cliente,
       PARSE_DATETIME('%Y-%m-%d %H:%M:%S', data_pedido) AS data_pedido,
       status
FROM bronze.pedidos
QUALIFY ROW_NUMBER() OVER (PARTITION BY id_pedido ORDER BY carregado_em DESC) = 1;

CREATE OR REPLACE TABLE silver.itens_pedido AS
SELECT CAST(id_pedido AS INT64) AS id_pedido,
       CAST(id_produto AS INT64) AS id_produto,
       CAST(quantidade AS INT64) AS quantidade,
       CAST(preco_unitario AS NUMERIC) AS preco_unitario
FROM bronze.itens_pedido
QUALIFY ROW_NUMBER() OVER (PARTITION BY id_pedido, id_produto ORDER BY carregado_em DESC) = 1;
