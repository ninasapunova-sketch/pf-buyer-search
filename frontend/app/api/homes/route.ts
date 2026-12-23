import previews from "../../../lib/photo-previews.json";
import snapshot from "../../../lib/preview-homes.json";
import market from "../../../lib/market.json";
import { approvedPhotos } from "../../../lib/marina";

// Publish a consistent Supabase snapshot with its checked photos in one deployment.
// The export contains only the fields approved for this shared prototype.
const groups = ["Dubai Marina","Jumeirah Village Circle","Arjan"].map(
  area => snapshot.filter(row => row.community === area)
);
const homes = Array.from({length:Math.max(...groups.map(group=>group.length))},
  (_,i)=>groups.map(group=>group[i]).filter(Boolean)).flat().map(row=>({
    ...row,
    market:market.find(m=>m.community===row.community && m.bedrooms===row.bedrooms),
    listing_images:[0,1,2].map(position=>({
      kind:"photo", position,
      preview:previews[approvedPhotos[row.galleryId][position].sha256 as keyof typeof previews],
      object_path:"/photos/"+approvedPhotos[row.galleryId][position].sha256+".jpg"
    }))
  }));

type Evidence = {gallery_id:string, evidence:string[], related:Record<string,string>};
export const dynamic = "force-dynamic";

async function loadIndex() {
  const {VERCEL_ENV, BUYER_EVIDENCE_KEY:access_key,NEXT_PUBLIC_SUPABASE_URL:url,
    NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY:apikey}=process.env;
  const index = new Map<string,Evidence>();
  if(VERCEL_ENV==="production" || !access_key || !url || !apikey) return index;
  try {
    const response = await fetch(url+"/rest/v1/rpc/buyer_evidence",{
      method:"POST", headers:{apikey,"Content-Type":"application/json"},
      body:JSON.stringify({access_key}),cache:"no-store",signal:AbortSignal.timeout(5000)
    });
    if(!response.ok) throw Error(String(response.status));
    const rows:Evidence[]=await response.json();
    for(const row of rows) {
      if(Array.isArray(row.evidence) && row.evidence.every(v=>typeof v==="string" && v.length<=90))
        index.set(row.gallery_id,row);
    }
  } catch { console.warn("Buyer evidence feed unavailable"); }
  return index;
}

export async function GET() {
  const index=await loadIndex();
  let matched=0;
  const payload=homes.map(home=>{
    const data=index.get(home.galleryId);
    if(data) matched++;
    return {...home,evidence:data?.evidence||[],related:data?.related||{},indexed:!!data};
  });
  console.info("buyer_index",matched,homes.length);
  return Response.json(payload,{headers:{"Cache-Control":"private, max-age=120"}});
}
