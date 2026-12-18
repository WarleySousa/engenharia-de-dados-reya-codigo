-- Uma carga "esvazia e enche" sem transação. A carga falha no meio.
\set ON_ERROR_STOP off
CREATE TEMP TABLE painel AS SELECT * FROM dw.vendas_mensais;

SELECT COUNT(*) AS linhas_antes FROM painel;
TRUNCATE painel;
SELECT 1 / 0;                    -- a carga quebra aqui
SELECT COUNT(*) AS linhas_depois_da_falha FROM painel;
