-- Evite: colar o que a pessoa digitou dentro do comando.
-- No campo de e-mail alguém digitou:  x' OR '1'='1
SELECT COUNT(*) AS clientes_expostos FROM clientes WHERE email = 'x' OR '1'='1';

-- Prefira: enviar o valor separado do comando (parâmetro).
PREPARE busca (text) AS SELECT COUNT(*) AS clientes_expostos FROM clientes WHERE email = $1;
EXECUTE busca('x'' OR ''1''=''1');
