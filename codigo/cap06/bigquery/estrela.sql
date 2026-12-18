SELECT p.categoria, SUM(f.valor) AS total_vendido
FROM estrela.fato_itens AS f
JOIN estrela.dim_produto AS p USING (sk_produto)
WHERE f.status_pedido = 'pago'
GROUP BY p.categoria
ORDER BY total_vendido DESC;
