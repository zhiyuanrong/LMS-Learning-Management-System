import { cookies } from "next/headers";

export async function DashboardWelcome() {
  const session = (await cookies()).get("sessionid");
  let username: string | null = null;

  if (session) {
    const baseUrl = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
    const response = await fetch(new URL("/api/dashboard/welcome/", baseUrl), {
      headers: { Cookie: `sessionid=${session.value}` },
      cache: "no-store",
    }).catch(() => null);

    if (response?.ok) {
      const data: { username: string | null } = await response.json();
      username = data.username;
    }
  }

  return <h1 className="dashboard-welcome">{username ? `Welcome, ${username}!` : "Welcome, Anteater!"}</h1>;
}
