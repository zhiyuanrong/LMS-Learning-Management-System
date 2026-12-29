import { pendingVerificationWatch } from "../../../account/pending-email";

const headers = { "Cache-Control": "private, no-store" };

export async function GET() {
  const token = await pendingVerificationWatch();
  if (!token) return Response.json({ status: "expired" }, { headers });
  const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL("/api/account/verification-status/", base), {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
    signal: AbortSignal.timeout(8000),
  }).catch(() => null);
  if (response?.status === 401) return Response.json({ status: "expired" }, { headers });
  if (response?.ok) {
    const result = await response.json().catch(() => null);
    if (result?.status === "verified" || result?.status === "pending") {
      return Response.json({ status: result.status }, { headers });
    }
  }
  // A temporarily unavailable backend does not mean the verification expired.
  return Response.json({ status: "unavailable" }, { status: 503, headers });
}
