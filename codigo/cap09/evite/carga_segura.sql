-- Prefira: tudo dentro de uma transação. Se falhar, nada muda.
\set ON_ERROR_STOP off
CREATE TEMP TABLE painel AS SELECT * FROM dw.vendas_mensais;

BEGIN;
TRUNCATE painel;
SELECT 1 / 0;                    -- a carga quebra aqui
ROLLBACK;
SELECT COUNT(*) AS linhas_depois_da_falha FROM painel;
