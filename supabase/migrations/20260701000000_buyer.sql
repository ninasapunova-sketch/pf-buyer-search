create table public.listings (
 id text primary key, source text not null, listing_id text, source_url text,
 first_seen text not null, last_seen text not null, data_origin text not null,
 data_license text, emirate text, community text, subcommunity text,
 building_or_project text, property_type text, price_aed double precision, bedrooms integer,
 bathrooms integer, area_sqft double precision, completion_status text, title text, description text,
 record jsonb not null, image_inventory jsonb not null, fingerprint text not null,
 unique(source, listing_id)
);
create index on public.listings(community, property_type, price_aed);
create index on public.listings(subcommunity);
create index on public.listings(building_or_project);
create index on public.listings(price_aed, id);
create index on public.listings(last_seen desc, id);
create index on public.listings(property_type, bedrooms, bathrooms);
create index on public.listings(area_sqft);
create index on public.listings(emirate, completion_status);
create index on public.listings using gin(to_tsvector('english',coalesce(title,'') || ' ' || coalesce(description,'')));

create table public.listing_images (
 listing_key text references public.listings on delete cascade,
 kind text not null, position integer not null, is_cover integer not null,
 object_path text unique not null, width integer not null, height integer not null,
 attribution text, license text, placeholder integer, optimized_sha256 text not null,
 primary key(listing_key,kind,position)
);

alter table public.listings enable row level security;
alter table public.listing_images enable row level security;
revoke all on public.listings, public.listing_images from public, anon, authenticated;
grant all on public.listings, public.listing_images to service_role;
grant select(id, source, listing_id, first_seen, last_seen, emirate, community,
 subcommunity, building_or_project, property_type, price_aed, bedrooms, bathrooms,
 area_sqft, completion_status, title, description) on public.listings to authenticated;
grant select on public.listing_images to authenticated;
create policy buyer_read on public.listings for select to authenticated
 using ((select auth.jwt())->'app_metadata'->>'buyer' = 'true');
create policy buyer_read on public.listing_images for select to authenticated
 using ((select auth.jwt())->'app_metadata'->>'buyer' = 'true');

insert into storage.buckets(id,name,public,allowed_mime_types)
 values ('buyer-photos','buyer-photos',false,array['image/webp']);
create policy buyer_photos on storage.objects for select to authenticated
 using (bucket_id='buyer-photos' and exists
 (select 1 from public.listing_images where object_path = storage.objects.name));

-- Commit the gallery and source snapshot together, after object uploads.
create function public.publish_listing(item jsonb, gallery jsonb)
returns void language plpgsql security invoker set search_path = '' as $$
begin
 insert into public.listings select * from jsonb_populate_record(null::public.listings,item)
 on conflict(id) do update set
 source=excluded.source,
 listing_id=excluded.listing_id,
 source_url=excluded.source_url,
 first_seen=excluded.first_seen,
 last_seen=excluded.last_seen,
 data_origin=excluded.data_origin,
 data_license=excluded.data_license,
 emirate=excluded.emirate,
 community=excluded.community,
 subcommunity=excluded.subcommunity,
 building_or_project=excluded.building_or_project,
 property_type=excluded.property_type,
 price_aed=excluded.price_aed,
 bedrooms=excluded.bedrooms,
 bathrooms=excluded.bathrooms,
 area_sqft=excluded.area_sqft,
 completion_status=excluded.completion_status,
 title=excluded.title,
 description=excluded.description,
 record=excluded.record,
 image_inventory=excluded.image_inventory,
 fingerprint=excluded.fingerprint;
 delete from public.listing_images where listing_key=item->>'id';
 insert into public.listing_images select * from jsonb_populate_recordset(null::public.listing_images,gallery);
end $$;
revoke execute on function public.publish_listing(jsonb,jsonb) from public,anon,authenticated;
grant execute on function public.publish_listing(jsonb,jsonb) to service_role;

-- Existing permissive policies for other buckets must not grant buyer writes.
create policy buyer_no_insert on storage.objects as restrictive for insert to anon, authenticated
 with check (bucket_id <> 'buyer-photos');
create policy buyer_no_update on storage.objects as restrictive for update to anon, authenticated
 using (bucket_id <> 'buyer-photos') with check (bucket_id <> 'buyer-photos');
create policy buyer_no_delete on storage.objects as restrictive for delete to anon, authenticated
 using (bucket_id <> 'buyer-photos');
