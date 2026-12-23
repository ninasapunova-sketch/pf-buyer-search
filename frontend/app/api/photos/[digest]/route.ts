import { photoSources } from "../../../../lib/marina";

// Resolve approved photo digests locally.
export async function GET(request: Request, ctx: {params: Promise<{digest: string}>}) {
  const {digest} = await ctx.params;
  if (!photoSources.has(digest)) return new Response(null, {status:404});
  return Response.redirect(new URL("/photos/"+digest+".jpg",request.url),307);
}
