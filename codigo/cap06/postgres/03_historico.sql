-- A cliente 79 mudou para Curitiba em 1º de abril de 2026.
-- Em vez de apagar a cidade antiga, fechamos a linha e abrimos outra.
-- Pode rodar de novo: se a mudança já foi feita, nada acontece.
SET client_encoding TO 'UTF8';

BEGIN;

UPDATE dim_cliente
SET valido_ate = DATE '2026-03-31', atual = false
WHERE id_cliente = 79 AND atual AND cidade <> 'Curitiba';

INSERT INTO dim_cliente (id_cliente, nome, email, cidade, uf, valido_de, valido_ate, atual)
SELECT id_cliente, nome, email, 'Curitiba', 'PR', DATE '2026-04-01', DATE '9999-12-31', true
FROM dim_cliente
WHERE id_cliente = 79 AND NOT atual AND valido_ate = DATE '2026-03-31'
  AND NOT EXISTS (SELECT 1 FROM dim_cliente WHERE id_cliente = 79 AND atual);

COMMIT;
