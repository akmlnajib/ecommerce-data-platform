-- macros/generate_schema_name.sql
--
-- Override dbt's default schema name generation.
-- By default, dbt prefixes the schema with the target schema name
-- (e.g., public_staging). This macro removes that prefix so
-- our models land in exactly: staging / intermediate / mart.
--
-- Source: https://docs.getdbt.com/docs/build/custom-schemas

{% macro generate_schema_name(custom_schema_name, node) -%}

    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}

{%- endmacro %}
