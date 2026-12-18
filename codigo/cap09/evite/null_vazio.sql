-- No CSV, o campo vazio entra como NULL. Compare as duas formas de procurar e-mail ausente.
SELECT COUNT(*) FILTER (WHERE trim(cliente_email) = '')                   AS achadas_assim_errado,
       COUNT(*) FILTER (WHERE trim(COALESCE(cliente_email, '')) = '')     AS achadas_assim_certo
FROM stg.vendas;
