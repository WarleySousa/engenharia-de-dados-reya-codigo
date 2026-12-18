SELECT t.mes, c.cidade, SUM(f.valor) AS total
FROM fato_itens AS f
JOIN dim_cliente AS c USING (sk_cliente)
JOIN dim_data    AS t USING (sk_data)
WHERE c.id_cliente = 79 AND f.status_pedido = 'pago'
GROUP BY t.mes, c.cidade
ORDER BY t.mes;
