import { cookies } from "next/headers";
import { AccountMenu } from "./account-menu";

export async function AccountStatus() {
  const session = (await cookies()).get("sessionid");
  let username: string | null = null;
  if (session) {
    const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
    const response = await fetch(new URL("/api/dashboard/welcome/", base), {
      headers: { Cookie: `sessionid=${session.value}` },
      cache: "no-store",
    }).catch(() => null);
    if (response?.ok) ({ username } = await response.json());
  }
  return <AccountMenu key={username ?? "guest"} username={username} />;
}
