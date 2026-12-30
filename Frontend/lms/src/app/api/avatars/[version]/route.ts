const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const missing = () => new Response(null, { status: 404, headers: { "Cache-Control": "no-store" } });

export async function GET(_request: Request, { params }: { params: Promise<{ version: string }> }) {
  const { version } = await params;
  if (!uuid.test(version)) return missing();
  const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL(`/api/account/avatars/${version}/`, base), {
    cache: "no-store", signal: AbortSignal.timeout(8000),
  }).catch(() => null);
  if (response?.status === 404) return missing();
  if (!response?.ok || response.headers.get("Content-Type") !== "image/jpeg") {
    return new Response(null, { status: 503, headers: { "Cache-Control": "no-store" } });
  }
  return new Response(response.body, {
    headers: {
      "Content-Type": "image/jpeg",
      "Cache-Control": "public, max-age=60, s-maxage=60",
      "X-Content-Type-Options": "nosniff",
    },
  });
}
