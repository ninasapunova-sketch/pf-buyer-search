with periods as (
  select community, bedrooms, extract(year from transaction_date) as yr,
    count(*) as n, percentile_cont(0.5) within group (order by price_aed/size_sqm) as price
  from public.dld_sales_transactions
  where (transaction_date between '2025-01-01' and '2025-12-19'
      or transaction_date between '2026-01-01' and '2026-12-19')
    and price_aed>0 and size_sqm>0 and coalesce(flags,'') not like '%lease_to_own%'
  group by 1,2,3
)
select community, bedrooms, a.n as prior_count,b.n as recent_count,
  round(a.price) as prior_sqm,round(b.price) as recent_sqm,
  round(((b.price/a.price-1)*100)::numeric, 4) as yoy
from periods a join periods b using(community,bedrooms)
where a.yr=2025 and b.yr=2026 and least(a.n,b.n)>=10
order by 1,2;
