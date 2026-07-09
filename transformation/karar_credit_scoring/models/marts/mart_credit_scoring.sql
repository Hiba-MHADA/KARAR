with clients as (
    select * from {{ ref('stg_clients') }}
),

credit_history as (
    select * from {{ ref('stg_credit_history') }}
)

select
    c.client_id,
    c.age,
    case
        when c.age < 25 then '<25'
        when c.age between 25 and 40 then '25-40'
        when c.age between 41 and 60 then '41-60'
        else '60+'
    end as age_bracket,
    c.sex,
    c.job_code,
    c.job_level,
    c.housing,
    ch.saving_accounts,
    ch.checking_account,
    ch.credit_amount,
    ch.duration,
    ch.purpose,
    round(ch.credit_amount / nullif(ch.duration, 0), 2) as amount_per_month
from clients c
left join credit_history ch
    on c.client_id = ch.client_id