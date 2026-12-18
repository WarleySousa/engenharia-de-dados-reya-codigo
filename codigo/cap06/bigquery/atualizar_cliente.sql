-- No sandbox isto é recusado: comandos de alteração (DML) exigem faturamento.
UPDATE estrela.dim_cliente
SET valido_ate = DATE '2026-03-31', atual = FALSE
WHERE id_cliente = 79;
