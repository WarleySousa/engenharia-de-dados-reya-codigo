-- Sem saber o grão, "contar linhas" parece contar pedidos.
SELECT COUNT(*)                  AS linhas,
       COUNT(DISTINCT id_pedido) AS pedidos
FROM fato_itens;
