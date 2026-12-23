// Run against a running preview with node check-gallery.mjs http://localhost:3000
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";

const snapshot = Object.assign(JSON.parse(await readFile(new URL("./lib/additional-photos.json",import.meta.url))), JSON.parse(await readFile(new URL("./lib/marina-photos.json", import.meta.url))));
const base = new URL(process.argv[2]);
const feed = await fetch(new URL("/api/homes", base));
assert.equal(feed.status, 200);
const homes = await feed.json();
assert.equal(new Set(homes.map(h => h.galleryId)).size, Object.keys(snapshot).length);
const sources = new Set();
for (const home of homes) {
  const expected = snapshot[home.galleryId];
  assert.ok(expected);
  assert.deepEqual(home.listing_images.map(x => x.position), [0, 1, 2]);
  for (const frame of home.listing_images) {
    const digest = expected[frame.position].sha256;
    assert.equal(frame.object_path, "/photos/" + digest + ".jpg");
    sources.add(digest);
  }
}
assert.equal(sources.size, new Set(Object.values(snapshot).flatMap(g=>Object.values(g).map(f=>f.sha256))).size);
const queue = [...sources];
await Promise.all(Array.from({length: 5}, async () => {
  while (queue.length) {
    const digest = queue.pop();
    const res = await fetch(new URL("/photos/" + digest + ".jpg", base));
    assert.equal(res.status, 200, digest);
    assert.equal(createHash("sha256").update(new Uint8Array(await res.arrayBuffer())).digest("hex"), digest);
  }
}));
console.log(homes.length, "galleries and", sources.size, "verified originals");
