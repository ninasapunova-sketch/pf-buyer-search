create table public.buyer_demo_copy (
 listing_key text primary key references public.listings(id) on delete cascade,
 synthetic_description text not null,
 kitchen text not null, occupancy text not null
);
alter table public.buyer_demo_copy enable row level security;
revoke all on public.buyer_demo_copy from anon,authenticated;
