SELECT (SELECT COUNT(*) FROM stg.vendas)      AS na_staging,
       (SELECT COUNT(*) FROM dw.vendas)       AS no_dw,
       (SELECT COUNT(*) FROM dw.quarentena)   AS na_quarentena;
