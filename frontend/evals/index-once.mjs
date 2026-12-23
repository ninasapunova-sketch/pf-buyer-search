import {indexOnce} from "../scripts/index-once.mjs";
import assert from "node:assert/strict";
const env={NEXT_PUBLIC_SUPABASE_URL:"local",NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY:"test",BUYER_INDEX_ONCE:"secret",OPENAI_API_KEY:"mock"};
let claimed=false, calls=0;
async function send(url,options){
  const body=JSON.parse(options.body);
  if(url.includes("openai")){
    calls++;
    assert.equal(body.store,false);
    assert.deepEqual(JSON.parse(body.input),["serene setting"]);
    return Response.json({status:"completed",usage:{total_tokens:30},output:[{type:"message",content:[{text:'["QUIET"]'}]}]});
  }
  if(body.result){
    assert.deepEqual(body.result.labels,{"serene setting":"QUIET"});
    assert.equal(body.result.tokens,30);
    return Response.json(true);
  }
  if(claimed)return Response.json([]);
  claimed=true;
  return Response.json(["serene setting"]);
}
assert.equal(await indexOnce(env,send),1);
assert.equal(await indexOnce(env,send),0);
assert.equal(calls,1);
await assert.rejects(indexOnce(env,async()=>Response.json(["name@example.org"])),/Invalid phrase/);
