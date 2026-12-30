import type { ReactNode } from "react";
import { GoogleAccount } from "./google-account";
import { AuthStage } from "./auth-shell";

export function AccountPage({ signUp = false, notice }: { signUp?: boolean; notice?: ReactNode }) {
  return (
    <AuthStage key={signUp ? "signup" : "signin"}>
      <h1 id="account-heading">{signUp ? "Create your account" : "Sign in to 999 HUB"}</h1>
      {notice}
      <GoogleAccount signUp={signUp} />
    </AuthStage>
  );
}
