-- Fails if amount_per_month does not match credit_amount / duration (rounded to 2 decimals).
-- Guards the derived-feature logic in mart_credit_scoring.sql against future edits
-- that could silently break the calculation.

select
    client_id,
    credit_amount,
    duration,
    amount_per_month,
    round(credit_amount / nullif(duration, 0), 2) as expected_amount_per_month
from {{ ref('mart_credit_scoring') }}
where duration != 0
  and abs(amount_per_month - round(credit_amount / nullif(duration, 0), 2)) > 0.01