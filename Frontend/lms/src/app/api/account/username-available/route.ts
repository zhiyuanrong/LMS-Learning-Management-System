import { cookies } from "next/headers";

export async function GET(request: Request) {
  const params = new URL(request.url).searchParams;
  const username = params.get("username") ?? "";
  const editing = params.get("editing") === "1";
  const headers = { "Cache-Control": "private, no-store" };
  if (username.length > 150) return Response.json({ available: false, message: "Use at most 150 characters." }, { headers });
  const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const url = new URL("/api/account/username-available/", base);
  url.searchParams.set("username", username);
  if (editing) url.searchParams.set("editing", "1");
  const session = editing ? (await cookies()).get("sessionid") : undefined;
  const response = await fetch(url, {
    headers: session ? { Cookie: `sessionid=${session.value}` } : undefined,
    cache: "no-store",
    signal: AbortSignal.timeout(7000),
  }).catch(() => null);
  if (!response?.ok) return Response.json({ error: "Could not check username." }, { status: 503, headers });
  return Response.json(await response.json(), { headers });
}
