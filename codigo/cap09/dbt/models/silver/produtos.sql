select cast(id_produto as int64) as id_produto, nome, categoria, cast(preco as numeric) as preco
from {{ source('bronze', 'produtos') }}
