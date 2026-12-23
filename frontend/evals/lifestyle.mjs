import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
import vm from "node:vm";
const buyer = readFileSync(new URL("../public/buyer/buyer.js",import.meta.url),"utf8");
const section=(start,end)=>buyer.slice(buyer.indexOf(start),buyer.indexOf(end,buyer.indexOf(start)));
const rows=[
 {id:"a",p:100,evidence:[],description:"Quiet street"},
 {id:"b",p:110,evidence:["double glazed windows"]},
 {id:"c",p:130,evidence:["Quiet street","near metro"]},
 {id:"d",p:300,evidence:["Quiet street","private pool"]},
];
const ctx=vm.createContext({mode:()=>"Buy",privateMode:false,h:{hidden:{}},inventory:()=>rows,
 reason:(r,x)=>r.p>x.max,uncertain:()=>false,esc:s=>s,searchSpark:'✦',icon:()=>''});
vm.runInContext(section("function interpret(","function ask(")+section("function matches(","const labels ="),ctx);
const start={max:200,beds:2,note:"",sort:"Best match"};
const x={...start};
const reply=ctx.lifestyle("I want somewhere quiet and peaceful.",start,x);
assert.match(reply,/1 direct match and 1 with related/);
assert.ok(!reply.includes("?"));
assert.equal(ctx.matches(x,rows).map(r=>r.id).join(),"c,b,a");
assert.equal(ctx.evidenceCard(rows[0],x),"");
assert.match(ctx.evidenceCard(rows[1],x),/Related detail/);
assert.equal(ctx.discover(x).map(o=>o.label).join(),"Near metro");
const next={...x};
assert.match(ctx.lifestyle("near schools",x,next),/No listing evidence/);
assert.equal(next.note,"");
assert.equal(ctx.matches(next,rows).map(r=>r.id).join(),"c,b,a");
ctx.lifestyle("Remove quiet",x,next);
assert.equal(next.interests.length,0);
assert.equal(ctx.interpret("spacious 2 bedroom",{...start,beds:3},null).x.beds,2);
const search=readFileSync(new URL("../public/buyer/search.js",import.meta.url),"utf8");
Object.assign(ctx,{flow:{intent:"Buy",base:start},norm:s=>s.toLowerCase(),placeIndex:()=>[],terms:()=>[]});
vm.runInContext(search.slice(search.indexOf("function readSearch"),search.indexOf("function countHomes")),ctx);
const result=ctx.readSearch("Quiet near metro");
assert.equal(result.x.interests.length,2);
assert.equal(result.x.max,200);
assert.equal(result.x.beds,2);

const inferred={evidence:[],related:{"serene setting":"QUIET"}};
assert.equal(ctx.evidenceScore(inferred,x),1);
assert.match(ctx.evidenceCard(inferred,x),/Related detail/);
assert.equal(ctx.evidenceCard(inferred,start),"");

rows[0].evidence=["floor-to-ceiling windows"];
rows[1].evidence=["marina view"];
ctx.norm=s=>s.toLowerCase().replace(/[^a-z0-9]+/g," ").trim();
ctx.placeIndex=()=>[["Dubai Marina",["marina"]]];
ctx.numberWords={two:2};
const windowSearch=ctx.readSearch("a spacious 2 bdr with down to floor windows.").x;
assert.equal(windowSearch.sort,"Largest area");
assert.equal(windowSearch.beds,2);
assert.ok(windowSearch.interests.includes("Floor-to-ceiling windows"));
assert.equal(ctx.matches(windowSearch,rows)[0].id,"a");
const view=ctx.readSearch("Marina view").x;
assert.ok(!view.places);
assert.ok(view.interests.includes("Marina view"));

rows[0].evidence=["Shared swimming pool"];
rows[1].evidence=["Swimming pool"];
rows[2].evidence=["Private pool"];
for (const [query,type,ids] of [
  ["a shared pool in the building","Shared pool",["a"]],
  ["pool in the building","Shared pool",["a"]],
  ["communal pool","Shared pool",["a"]],
  ["private pool","Private pool",["c"]],
  ["pool","Swimming pool",["a","b","c"]]
]){
  const search=ctx.readSearch(query).x;
  assert.deepEqual([...search.interests],[type]);
  assert.deepEqual(rows.slice(0,3).filter(r=>ctx.evidenceScore(r,search)===3).map(r=>r.id).sort(),ids);
}
