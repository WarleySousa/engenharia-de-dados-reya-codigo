-- Dimensões da estrela, em GoogleSQL. Pode rodar de novo: CREATE OR REPLACE.
CREATE SCHEMA IF NOT EXISTS estrela;

CREATE OR REPLACE TABLE estrela.dim_data AS
SELECT CAST(FORMAT_DATE('%Y%m%d', d) AS INT64) AS sk_data,
       d AS data,
       EXTRACT(YEAR FROM d) AS ano,
       EXTRACT(MONTH FROM d) AS mes,
       ['janeiro','fevereiro','março','abril','maio','junho',
        'julho','agosto','setembro','outubro','novembro','dezembro'][OFFSET(EXTRACT(MONTH FROM d) - 1)] AS nome_mes,
       EXTRACT(QUARTER FROM d) AS trimestre,
       MOD(EXTRACT(DAYOFWEEK FROM d) + 5, 7) + 1 AS dia_da_semana,
       MOD(EXTRACT(DAYOFWEEK FROM d) + 5, 7) + 1 >= 6 AS fim_de_semana
FROM UNNEST(GENERATE_DATE_ARRAY(DATE '2026-01-01', DATE '2026-06-30')) AS d;

CREATE OR REPLACE TABLE estrela.dim_cliente AS
SELECT ROW_NUMBER() OVER (ORDER BY id_cliente) AS sk_cliente,
       id_cliente, nome, email,
       COALESCE(cidade, 'não informada') AS cidade, uf,
       criado_em AS valido_de, DATE '9999-12-31' AS valido_ate, TRUE AS atual
FROM loja.clientes;

CREATE OR REPLACE TABLE estrela.dim_produto AS
SELECT ROW_NUMBER() OVER (ORDER BY id_produto) AS sk_produto,
       id_produto, nome, categoria, preco AS preco_lista
FROM loja.produtos;
