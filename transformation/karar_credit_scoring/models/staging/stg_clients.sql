with source as (
    select * from {{ source('raw', 'raw_clients') }}
)

select
    client_id,
    age,
    sex,
    job as job_code,
    case job
        when 0 then 'unskilled_non_resident'
        when 1 then 'unskilled_resident'
        when 2 then 'skilled'
        when 3 then 'highly_skilled'
        else 'unknown'
    end as job_level,
    housing
from source