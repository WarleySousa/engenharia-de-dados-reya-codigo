{{ config(materialized='view') }}

-- Junta os arquivos, tira as linhas repetidas e diz, para cada linha, se ela é válida.
with todas as (
    select id_pedido, data_pedido, cliente_email, cidade, status,
           id_produto, quantidade, preco_unitario
    from {{ source('bronze', 'vendas_sujas') }}
    union all
    select id_pedido, data_pedido, cliente_email, cidade, status,
           id_produto, quantidade, preco_unitario
    from {{ source('bronze', 'vendas_novas') }}
),

sem_repetidas as (
    select distinct * from todas
)

select *,
    case
        when not regexp_contains(coalesce(id_pedido, ''), r'^\d+$')
          or not regexp_contains(coalesce(id_produto, ''), r'^\d+$')
            then 'identificador inválido'
        when trim(coalesce(cliente_email, '')) = ''
            then 'cliente ausente'
        when not regexp_contains(coalesce(quantidade, ''), r'^-?\d+$')
            then 'quantidade inválida'
        when safe_cast(quantidade as int64) <= 0
            then 'quantidade não positiva'
        when not regexp_contains(
                 replace(coalesce(preco_unitario, ''), ',', '.'),
                 r'^\d+(\.\d+)?$')
            then 'preço inválido'
    end as motivo
from sem_repetidas
