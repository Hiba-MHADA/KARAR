-- Fails if mart_credit_scoring does not have exactly as many rows as raw_clients.
-- Protects against clients being silently dropped or duplicated by the LEFT JOIN
-- in mart_credit_scoring.sql.

with mart as (
    select count(*) as mart_count
    from {{ ref('mart_credit_scoring') }}
),

raw_source as (
    select count(*) as raw_count
    from {{ source('raw', 'raw_clients') }}
)

select mart.mart_count, raw_source.raw_count
from mart
cross join raw_source
where mart.mart_count != raw_source.raw_count