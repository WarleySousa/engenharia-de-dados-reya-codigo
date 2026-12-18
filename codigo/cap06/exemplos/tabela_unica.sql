-- Tudo em uma tabela só: os dados do cliente se repetem a cada item comprado.
SELECT COUNT(*)              AS linhas,
       COUNT(DISTINCT c.email) AS emails_diferentes
FROM itens_pedido AS i
JOIN pedidos  AS p ON p.id_pedido  = i.id_pedido
JOIN clientes AS c ON c.id_cliente = p.id_cliente;
