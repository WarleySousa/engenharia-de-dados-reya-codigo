-- Falha se existir mais de uma linha para o mesmo item de pedido.
select id_pedido, id_produto, count(*) as linhas
from {{ ref('vendas') }}
group by id_pedido, id_produto
having count(*) > 1
