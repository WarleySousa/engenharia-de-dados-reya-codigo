-- Carrega os arquivos CSV. Esvazia antes, então repetir não duplica.
SET client_encoding TO 'UTF8';

BEGIN;
TRUNCATE itens_pedido, pedidos, produtos, clientes;
\copy clientes FROM 'dados/clientes.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy produtos FROM 'dados/produtos.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy pedidos FROM 'dados/pedidos.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy itens_pedido FROM 'dados/itens_pedido.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
COMMIT;

ANALYZE;
