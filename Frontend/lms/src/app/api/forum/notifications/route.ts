import { cookies } from "next/headers";
import { forumMutation } from "@/app/forum/forum-mutation";

const headers = { "Cache-Control": "private, no-store" };

export async function GET() {
  const session = (await cookies()).get("sessionid");
  if (!session) return Response.json({ error: "Sign in." }, { status: 401, headers });
  const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL("/api/forum/notifications/", base), {
    headers: { Cookie: `sessionid=${session.value}` },
    cache: "no-store",
  }).catch(() => null);
  if (!response?.ok) {
    const result = await response?.json().catch(() => null);
    console.warn("Notifications upstream status:", response?.status ?? "unreachable");
    return Response.json({
      error: "Notifications unavailable.",
      code: result?.code === "notification_store_unavailable" ? result.code : "notification_service_unavailable",
    }, { status: response?.status === 401 ? 401 : 503, headers });
  }
  return Response.json(await response.json(), { headers });
}

export async function POST(request: Request) {
  // Browser-only mutation: reject cross-origin requests before using the session.
  if (request.headers.get("origin") !== new URL(request.url).origin) {
    return Response.json({ error: "Invalid origin." }, { status: 403, headers });
  }
  const body = await request.json().catch(() => null);
  if (!Number.isSafeInteger(body?.id) || body.id < 1) {
    return Response.json({ error: "Invalid notification." }, { status: 400, headers });
  }
  const result = await forumMutation(`/api/forum/notifications/${body.id}/read/`, "POST");
  return Response.json({ read: result.response?.ok ?? false }, {
    status: result.response?.ok ? 200 : result.response?.status === 404 ? 404 : 503, headers,
  });
}
