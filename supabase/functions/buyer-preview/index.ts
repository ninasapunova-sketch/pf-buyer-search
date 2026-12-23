import {createClient} from "npm:@supabase/supabase-js@2.120.1";

// Only the preview server calls this endpoint. Never accept client filters or object paths.
Deno.serve(async req => {
  const headers = {"X-Robots-Tag":"noindex, nofollow, noimageindex","Cache-Control":"no-store"};
  const digest = await crypto.subtle.digest("SHA-256",new TextEncoder().encode(req.headers.get("x-feed-key") ?? ""));
  if(req.method !== "GET" || Array.from(new Uint8Array(digest), b=>b.toString(16).padStart(2,"0")).join("") !== Deno.env.get("FEED_KEY_SHA256"))
    return new Response(null,{status:403,headers});
  try {
    const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
    const {data,error}=await db.from("listings")
      .select("id,community,building_or_project,subcommunity,price_aed,bedrooms,bathrooms,area_sqft,buyer_demo_copy(synthetic_description,kitchen,occupancy)")
      .in("community",["Arjan","Jumeirah Village Circle"])
      .eq("property_type","Apartment").eq("completion_status","ready")
      .in("bedrooms",[0,1]).gt("price_aed",0).gt("area_sqft",0)
      .order("first_seen",{ascending:false}).order("id").limit(1000);
    if(error||!data?.length)throw Error("inventory");
    const hex=(data:Uint8Array)=>Array.from(data,b=>b.toString(16).padStart(2,"0")).join("");
    const enc=new TextEncoder();
    return Response.json(await Promise.all(data.map(async ({id,buyer_demo_copy,...row})=>{
      const galleryId=hex(new Uint8Array(await crypto.subtle.digest("SHA-256",enc.encode(hex(enc.encode(id))))));
      const copy=Array.isArray(buyer_demo_copy)?buyer_demo_copy[0]:buyer_demo_copy;
      return {...row,galleryId,demo:copy&&{description:copy.synthetic_description,kitchen:copy.kitchen,occupancy:copy.occupancy}};
    })),{headers});
  }catch{
    return new Response(null,{status:503,headers});
  }
});
