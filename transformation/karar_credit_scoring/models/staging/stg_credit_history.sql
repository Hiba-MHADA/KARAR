with source as (
    select * from {{ source('raw', 'raw_credit_history') }}
)

select
    client_id,
    coalesce(saving_accounts, 'none') as saving_accounts,
    coalesce(checking_account, 'none') as checking_account,
    credit_amount,
    duration,
    purpose
from source