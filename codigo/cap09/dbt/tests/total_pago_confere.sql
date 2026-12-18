-- Conferência do negócio: o total pago tem de ser o que o sistema da loja registra.
select total
from (select sum(total) as total from {{ ref('vendas_mensais') }})
where total != 4513155.41
