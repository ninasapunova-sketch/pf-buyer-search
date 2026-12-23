import { getSupabaseConfig } from "../../../lib/supabase";

export async function GET() {
  const config = getSupabaseConfig();
  if (!config) return Response.json({ status: "unconfigured" }, { status: 503 });

  try {
    const response = await fetch(config.url + "/auth/v1/health", {
      headers: { apikey: config.key },
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(5000),
    });
    if (response.ok) return Response.json({ status: "ok" });
  } catch {
    // Keep upstream errors and request details private.
  }
  return Response.json({ status: "unavailable" }, { status: 503 });
}
