-- Por padrão o dbt junta o schema do perfil com o do modelo (dbt_loja_silver).
-- Aqui usamos o nome do modelo como está: silver e gold.
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
