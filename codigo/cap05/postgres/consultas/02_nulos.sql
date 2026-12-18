SELECT id_cliente, nome, uf
FROM clientes
WHERE cidade IS NULL
ORDER BY id_cliente;
