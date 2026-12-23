import {readFile,mkdir,writeFile} from "node:fs/promises";
import {createHash} from "node:crypto";
import assert from "node:assert/strict";
const load=async name=>JSON.parse(await readFile(new URL("./lib/"+name+".json",import.meta.url)));
const photos={...await load("additional-photos"),...await load("marina-photos")};
const previews=await load("photo-previews");
const homes=await load("preview-homes");
const market=await load("market");
const ids=new Set(homes.map(r=>r.galleryId));
assert.equal(ids.size,homes.length);
assert.deepEqual(ids,new Set(Object.keys(photos)));
const gallery=new URL("./public/gallery/",import.meta.url);
await mkdir(gallery,{recursive:true});
for(const home of homes){
  assert.ok(home.demo.description && market.some(m=>m.community===home.community && m.bedrooms===home.bedrooms));
  for(const i of [0,1,2]){
    const {sha256}=photos[home.galleryId][i];
    assert.ok(previews[sha256]?.startsWith("UklGR"), "Missing WebP for "+sha256);
    const bytes=await readFile(new URL("./public/photos/"+sha256+".jpg",import.meta.url));
    assert.equal(createHash("sha256").update(bytes).digest("hex"),sha256);
    await writeFile(new URL(sha256+".json",gallery),JSON.stringify({jpeg:bytes.toString("base64")}));
  }
}
console.log(homes.length,"complete galleries verified");
