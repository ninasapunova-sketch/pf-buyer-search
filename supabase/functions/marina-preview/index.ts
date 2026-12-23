import {createClient} from "npm:@supabase/supabase-js@2.120.1";

// Only the preview server calls this endpoint. Never accept client filters or object paths.
Deno.serve(async req => {
  const headers = {"X-Robots-Tag":"noindex, nofollow, noimageindex","Cache-Control":"no-store"};
  const digest = await crypto.subtle.digest("SHA-256",new TextEncoder().encode(req.headers.get("x-feed-key") ?? ""));
  if(req.method !== "GET" || Array.from(new Uint8Array(digest), b=>b.toString(16).padStart(2,"0")).join("") !== Deno.env.get("FEED_KEY_SHA256"))
    return new Response(null,{status:403,headers});
  try {
    const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
    const {data,error} = await db.from("listings")
      .select("building_or_project,subcommunity,price_aed,bedrooms,bathrooms,area_sqft,listing_images(position,object_path,kind)")
      .eq("community","Dubai Marina").ilike("property_type","apartment").eq("completion_status","ready")
      .in("bedrooms",[2,3]).gt("price_aed",0).gt("area_sqft",0)
      .eq("listing_images.kind","illustration").order("first_seen",{ascending:false}).order("id").limit(200);
    if(error || !data?.length) throw Error("inventory");
    const paths = data.flatMap(r=>r.listing_images.map(i=>i.object_path));
    if(!paths.every(p=>/^[a-f0-9]+\/synthetic\/[a-f0-9]+\.webp$/.test(p))) throw Error("path");
    const {data:images,error:failure} = await db.storage.from("buyer-photos").createSignedUrls(paths,7200);
    if(failure || !images) throw Error("storage");
    const urls = new Map(images.map(i=>[i.path,i.signedUrl]));
    return Response.json(data.map(r=>({...r,listing_images:r.listing_images.map(i=>({...i,object_path:urls.get(i.object_path)}))})),{headers});
  } catch(e) {
    console.error(e instanceof Error ? e.message : "feed unavailable");
    return new Response(null,{status:503,headers});
  }
});
