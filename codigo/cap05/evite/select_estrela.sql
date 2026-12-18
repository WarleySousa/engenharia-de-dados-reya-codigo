-- Evite: traz tudo, inclusive o que ninguém vai usar.
SELECT * FROM clientes ORDER BY id_cliente LIMIT 3;

-- Prefira: peça só o necessário.
SELECT id_cliente, nome, uf FROM clientes ORDER BY id_cliente LIMIT 3;
