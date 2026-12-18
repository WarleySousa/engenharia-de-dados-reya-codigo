SELECT COUNT(*) AS na_quarentena,
       (SELECT COUNT(*) FROM stg.vendas) AS na_staging,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM stg.vendas), 2) AS percentual
FROM dw.quarentena;
