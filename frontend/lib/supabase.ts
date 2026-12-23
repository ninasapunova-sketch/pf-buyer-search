import { createClient } from "@supabase/supabase-js";

export function getSupabaseConfig() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
  if (!url || !key?.startsWith("sb_publishable_")) return null;

  const project = URL.parse(url);
  if (!project || project.protocol !== "https:" || project.href !== project.origin + "/") {
    return null;
  }
  return { url: project.origin, key };
}

export function createSupabaseClient() {
  const config = getSupabaseConfig();
  if (!config) throw new Error("Check public Supabase configuration");
  return createClient(config.url, config.key);
}
