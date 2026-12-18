-- Gold: só pedidos pagos contam como venda.
select
    date_trunc(date(data_pedido), month) as mes,
    sum(valor) as total,
    count(distinct id_pedido) as pedidos
from {{ ref('vendas') }}
where status = 'pago'
group by mes
