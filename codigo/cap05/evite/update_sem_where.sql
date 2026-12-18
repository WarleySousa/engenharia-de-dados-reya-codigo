-- A linha abaixo faz o psql mostrar quantas linhas cada comando alterou.
\set QUIET off
-- Evite: sem WHERE, a mudança vale para a tabela inteira.
BEGIN;
UPDATE produtos SET preco = preco * 1.10;
ROLLBACK;

-- Prefira: confira com SELECT, altere dentro de uma transação e só então confirme.
BEGIN;
SELECT id_produto, nome, preco FROM produtos WHERE id_produto = 1;
UPDATE produtos SET preco = preco * 1.10 WHERE id_produto = 1;
ROLLBACK;
