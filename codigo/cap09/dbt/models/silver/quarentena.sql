-- As linhas que não passaram, com o motivo. Ninguém as joga fora: alguém precisa olhar.
select id_pedido, id_produto, cliente_email, quantidade, preco_unitario, motivo
from {{ ref('vendas_classificadas') }}
where motivo is not null
