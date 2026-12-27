import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

const allowedOrigins = new Set(["https://kaevoryn-studios.github.io"]);
const corsHeaders = (origin: string | null) => ({
  "Access-Control-Allow-Origin": origin && allowedOrigins.has(origin) ? origin : "https://kaevoryn-studios.github.io",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Vary": "Origin",
});

function json(status: number, body: Record<string, unknown>, origin: string | null) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...corsHeaders(origin), "Content-Type": "application/json", "Cache-Control": "no-store" },
  });
}

function toHex(bytes: Uint8Array) {
  return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
}

function toBase64Url(bytes: Uint8Array) {
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary).replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
}

async function readLimitedBody(req: Request, limit: number): Promise<string | null> {
  const reader = req.body?.getReader();
  if (!reader) return "";
  const chunks: Uint8Array[] = [];
  let total = 0;
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      total += value.byteLength;
      if (total > limit) {
        await reader.cancel();
        return null;
      }
      chunks.push(value);
    }
  } finally {
    reader.releaseLock();
  }
  const merged = new Uint8Array(total);
  let offset = 0;
  for (const chunk of chunks) {
    merged.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return new TextDecoder().decode(merged);
}

Deno.serve(async (req: Request) => {
  const origin = req.headers.get("origin");
  if (origin && !allowedOrigins.has(origin)) return json(403, { error: "Origin is not allowed." }, origin);

  if (req.method === "OPTIONS") {
    return new Response("ok", { headers: corsHeaders(origin) });
  }
  if (req.method !== "POST") return json(405, { error: "Method not allowed." }, origin);

  const contentType = req.headers.get("content-type") || "";
  if (!contentType.toLowerCase().includes("application/json")) {
    return json(415, { error: "Content-Type must be application/json." }, origin);
  }

  const authorization = req.headers.get("authorization") || "";
  const match = authorization.match(/^Bearer\s+(.+)$/i);
  if (!match) return json(401, { error: "A valid sign-in is required." }, origin);

  const supabaseUrl = Deno.env.get("SUPABASE_URL");
  const anonKey = Deno.env.get("SUPABASE_ANON_KEY");
  const serviceRoleKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  if (!supabaseUrl || !anonKey || !serviceRoleKey) {
    return json(503, { error: "Reservation service is not configured." }, origin);
  }

  const raw = await readLimitedBody(req, 2048);
  if (raw === null) return json(413, { error: "Request is too large." }, origin);

  let body: { asset_id?: unknown };
  try {
    body = JSON.parse(raw);
  } catch {
    return json(400, { error: "Invalid JSON request." }, origin);
  }
  if (!body || typeof body !== "object" || Array.isArray(body)
      || Object.keys(body).length !== 1 || typeof body.asset_id !== "string"
      || !/^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(body.asset_id)) {
    return json(400, { error: "A valid asset_id is required." }, origin);
  }

  const accessToken = match[1];
  const authClient = createClient(supabaseUrl, anonKey, {
    auth: { persistSession: false, autoRefreshToken: false, detectSessionInUrl: false },
  });
  const { data: authData, error: authError } = await authClient.auth.getUser(accessToken);
  const actor = authData?.user;
  if (authError || !actor || !actor.email_confirmed_at) {
    return json(401, { error: "A confirmed, authenticated account is required." }, origin);
  }

  const serviceClient = createClient(supabaseUrl, serviceRoleKey, {
    auth: { persistSession: false, autoRefreshToken: false, detectSessionInUrl: false },
  });

  const secretBytes = crypto.getRandomValues(new Uint8Array(32));
  const reservationToken = toBase64Url(secretBytes);
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(reservationToken));
  const tokenHash = toHex(new Uint8Array(digest));

  const { data, error } = await serviceClient.rpc("evermore_create_media_upload_reservation", {
    p_actor_id: actor.id,
    p_asset_id: body.asset_id,
    p_token_hash: tokenHash,
  });

  if (error || !data || !Array.isArray(data) || data.length !== 1) {
    // Keep authorization, membership, and asset-existence failures indistinguishable.
    const conflict = error?.code === "55000";
    return json(conflict ? 409 : 403, {
      error: conflict ? "A reservation is already active or the asset is not ready." : "This asset is not authorized for reservation.",
    }, origin);
  }

  const reservation = data[0] as { reservation_id: string; expires_at: string };
  return json(201, {
    reservation_id: reservation.reservation_id,
    reservation_token: reservationToken,
    expires_at: reservation.expires_at,
    upload_url_created: false,
    message: "Reservation created. No media upload URL has been issued.",
  }, origin);
});
