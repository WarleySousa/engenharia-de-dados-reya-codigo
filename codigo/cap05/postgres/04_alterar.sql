-- Inserir, alterar e apagar dentro de uma transação que é desfeita no final.
BEGIN;

INSERT INTO produtos (id_produto, nome, categoria, preco)
VALUES (51, 'Abajur', 'Casa', 89.90);

UPDATE produtos SET preco = 79.90 WHERE id_produto = 51;

SELECT id_produto, nome, preco FROM produtos WHERE id_produto = 51;

DELETE FROM produtos WHERE id_produto = 51;

ROLLBACK;
