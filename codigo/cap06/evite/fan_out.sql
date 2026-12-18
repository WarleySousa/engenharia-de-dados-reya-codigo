-- Evite: juntar pela chave natural. A cliente 79 agora tem duas linhas na dimensão.
SELECT SUM(f.valor) AS total_duplicado
FROM fato_itens AS f
JOIN dim_cliente AS atual ON atual.sk_cliente = f.sk_cliente
JOIN dim_cliente AS todas ON todas.id_cliente = atual.id_cliente
WHERE atual.id_cliente = 79 AND f.status_pedido = 'pago';

-- Prefira: juntar pela chave substituta, que aponta para uma linha só.
SELECT SUM(f.valor) AS total_correto
FROM fato_itens AS f
JOIN dim_cliente AS c ON c.sk_cliente = f.sk_cliente
WHERE c.id_cliente = 79 AND f.status_pedido = 'pago';
