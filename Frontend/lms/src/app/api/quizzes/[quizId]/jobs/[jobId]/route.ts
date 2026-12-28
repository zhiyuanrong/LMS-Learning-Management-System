import { cookies } from "next/headers";

const headers = { "Cache-Control": "private, no-store" };

export async function GET(_request: Request, { params }: { params: Promise<{ quizId: string; jobId: string }> }) {
  const { quizId, jobId } = await params;
  if (!/^[1-9][0-9]*$/.test(quizId) || !/^[1-9][0-9]*$/.test(jobId)) {
    return Response.json({ error: "Invalid submission." }, { status: 400, headers });
  }
  const session = (await cookies()).get("sessionid");
  if (!session) return Response.json({ error: "Sign in again." }, { status: 401, headers });
  const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL(`/api/quizzes/${quizId}/jobs/${jobId}/`, base), {
    cache: "no-store",
    headers: { Cookie: `sessionid=${session.value}` },
    signal: AbortSignal.timeout(55_000),
  }).catch(() => null);
  if (!response) return Response.json({ error: "Grading status unavailable." }, { status: 503, headers });
  const data = await response.json().catch(() => null);
  return Response.json(data ?? { error: "Grading status unavailable." }, { status: data ? response.status : 503, headers });
}
