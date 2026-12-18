-- Só as linhas válidas, com tipos de verdade e textos padronizados.
select
    cast(id_pedido as int64) as id_pedido,
    cast(id_produto as int64) as id_produto,
    if(strpos(data_pedido, '/') > 0,
       parse_datetime('%d/%m/%Y %H:%M:%S', data_pedido),
       parse_datetime('%Y-%m-%d %H:%M:%S', data_pedido)) as data_pedido,
    lower(trim(cliente_email)) as cliente_email,
    coalesce(nullif(cidade, ''), 'não informada') as cidade,
    status,
    cast(quantidade as int64) as quantidade,
    cast(replace(preco_unitario, ',', '.') as numeric) as preco_unitario,
    cast(quantidade as int64) * cast(replace(preco_unitario, ',', '.') as numeric) as valor
from {{ ref('vendas_classificadas') }}
where motivo is null
