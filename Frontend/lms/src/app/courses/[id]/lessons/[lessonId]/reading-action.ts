"use server";

import { cookies } from "next/headers";
import { revalidatePath } from "next/cache";

export async function recordReading(lessonId: number): Promise<boolean> {
  if (!Number.isSafeInteger(lessonId) || lessonId < 1) return false;
  const session = (await cookies()).get("sessionid");
  if (!session) return false;
  const base = new URL(process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000");
  const sessionCookie = `sessionid=${session.value}`;
  const csrf = await fetch(new URL("/api/account/csrf/", base), {
    headers: { Cookie: sessionCookie },
    cache: "no-store",
  }).catch(() => null);
  const csrfCookie = csrf?.headers.getSetCookie().find((item) => item.startsWith("csrftoken="))?.split(";")[0];
  const csrfData = await csrf?.json().catch(() => null);
  if (!csrf?.ok || !csrfCookie || typeof csrfData?.token !== "string") return false;
  const response = await fetch(new URL(`/api/lessons/${lessonId}/reading/`, base), {
    method: "POST",
    headers: { Cookie: `${sessionCookie}; ${csrfCookie}`, Origin: base.origin,
      "X-CSRFToken": csrfData.token, "Content-Type": "application/json" },
    body: "{}",
    cache: "no-store",
  }).catch(() => null);
  const result = await response?.json().catch(() => null);
  if (!response?.ok || result?.recorded !== true) return false;
  if (result.new_study_day) {
    revalidatePath("/");
    revalidatePath("/profile");
  }
  return true;
}
