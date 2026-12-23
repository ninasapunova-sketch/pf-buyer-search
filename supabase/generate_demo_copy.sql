-- Add missing demo text. Never replace the source listings.description.
with src as (select *, row_number() over(order by id) n,
case when description ~* 'closed kitchen|separate kitchen' then 'Closed' when description ~* 'open[ -](plan[ -])?kitchen' then 'Open' else 'Unknown' end kt,
case when description ~* 'currently rented|currently tenanted|tenanted until|rented until' then 'Tenanted' when description ~* 'currently vacant|vacant now|vacant and ready' then 'Vacant' else 'Unknown' end occ
from listings where community='Dubai Marina')
insert into buyer_demo_copy
select id,
format((array['At %s in Dubai Marina, this %s-bedroom apartment offers %s sq ft of living space.','Set in %s, Dubai Marina, this %s-bedroom home spans %s sq ft.','Explore %s in Dubai Marina with this %s-bedroom apartment measuring %s sq ft.','For sale in %s, Dubai Marina. This %s-bedroom apartment has a floor area of %s sq ft.'])[1+n%4],
building_or_project,bedrooms,to_char(area_sqft,'FM99,999,990'))||
format(' With %s bathrooms, the apartment is offered at AED %s.',bathrooms,to_char(price_aed,'FM99,999,999,990'))||E'\n\n'||
case when bedrooms=3 then 'The third bedroom gives you the option of a separate workspace or a guest room.' else 'The second bedroom could double as a study or a guest room.' end||
case kt when 'Open' then ' The listing mentions an open kitchen.' when 'Closed' then ' The listing mentions a separate kitchen.' else ' Ask for a floor plan to see how the kitchen connects to the living area.' end||
case occ when 'Tenanted' then ' The listing mentions a tenancy. Confirm the lease end date before planning a move.' when 'Vacant' then ' The listing describes the unit as vacant. Confirm possession before arranging a move.' else ' Confirm the handover date directly with the agent.' end||E'\n\n'||
(array['Before arranging a viewing, ask about the annual service charges and the parking allocation.','For a closer comparison with nearby units, request the latest service charge statement and a breakdown of the usable indoor area.','At the viewing, check the outlook from each bedroom and the distance from the building entrance to the promenade.','Ask the agent for a recent walkthrough and a list of any furnishings included in the sale.'])[1+(n/4)%4],kt,occ from src on conflict do nothing;
-- Export these preview-only fields to frontend/lib/demo-copy.json, keyed by gallery ID.
select jsonb_object_agg(encode(sha256(convert_to(encode(convert_to(listing_key,'UTF8'),'hex'),'UTF8')),'hex'),
  jsonb_build_object('description',synthetic_description,'kitchen',kitchen,'occupancy',occupancy))
from public.buyer_demo_copy;
insert into public.buyer_demo_copy(listing_key,synthetic_description,kitchen,occupancy)
select id,format('%s in %s offers this %s for AED %s. The apartment spans %s sq ft and has %s %s.',building_or_project,community,case when bedrooms=0 then 'studio' else 'one-bedroom home' end,to_char(price_aed,'FM999,999,990'),to_char(area_sqft,'FM999,990'),bathrooms,case when bathrooms=1 then 'bathroom' else 'bathrooms' end)||E'\n\n'||case when bedrooms=0 then 'Ask for a measured floor plan to check where a bed, dining table and storage would fit in the main living space.' else 'A separate bedroom gives you flexibility to keep the living space for entertaining or working from home.' end ||' Compare service charges and parking allocations with similar apartments in '||community||'. Confirm the current tenancy and possession date with the agent before making an offer.',
case when description ~* 'closed kitchen|separate kitchen' then 'Closed' when description ~* 'open[ -](plan[ -])?kitchen' then 'Open' else 'Unknown' end,
case when description ~* 'currently rented|currently tenanted|tenanted until|rented until' then 'Tenanted' when description ~* 'currently vacant|vacant now|vacant and ready' then 'Vacant' else 'Unknown' end
from public.listings where community in ('Arjan','Jumeirah Village Circle') and bedrooms in (0,1) and property_type='Apartment' and bathrooms is not null on conflict do nothing;
insert into public.buyer_demo_copy(listing_key,synthetic_description,kitchen,occupancy)
select id,format('This one-bedroom apartment in %s, %s, is offered at AED %s. It measures %s sq ft.',building_or_project,community,to_char(price_aed,'FM999,999,990'),to_char(area_sqft,'FM999,990')) ||
 E'\n\nConfirm the bathroom count, occupancy and annual service charges with the agent. Ask for the floor plan to compare usable living space with similar one-bedroom apartments nearby.', 'Unknown','Unknown'
from public.listings where community in ('Arjan','Jumeirah Village Circle') and bedrooms=1 and property_type='Apartment' and bathrooms is null on conflict do nothing;
