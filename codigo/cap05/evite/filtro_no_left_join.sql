-- Evite: o filtro no WHERE elimina quem não tem pedido cancelado.
SELECT COUNT(DISTINCT c.id_cliente) AS clientes_no_relatorio
FROM clientes AS c
LEFT JOIN pedidos AS p ON p.id_cliente = c.id_cliente
WHERE p.status = 'cancelado';

-- Prefira: o filtro no ON mantém todos os clientes.
SELECT COUNT(DISTINCT c.id_cliente) AS clientes_no_relatorio
FROM clientes AS c
LEFT JOIN pedidos AS p ON p.id_cliente = c.id_cliente
                      AND p.status = 'cancelado';
