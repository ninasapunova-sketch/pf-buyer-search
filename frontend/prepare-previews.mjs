// Rebuild alongside the approved photo snapshot. Keep the API below Vercel's response limit.
import sharp from "sharp";
import { readdir, writeFile } from "node:fs/promises";
const previews = {};
for (const file of (await readdir("public/photos")).sort()) {
  if (!/^[a-f0-9]{64}\.jpg$/.test(file)) continue;
  const bytes = await sharp("public/photos/"+file).rotate().resize({ width: 156, height: 106, fit:"inside" }).webp({quality:45}).toBuffer();
  previews[file.slice(0,-4)] = bytes.toString("base64");
}
await writeFile("lib/photo-previews.json",JSON.stringify(previews,null,1)+"\n");
