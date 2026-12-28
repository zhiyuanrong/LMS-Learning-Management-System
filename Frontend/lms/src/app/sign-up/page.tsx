import { privateMetadata } from "@/lib/seo";
import { AccountPage } from "../account/account-page";

export const metadata = { ...privateMetadata, title: "Sign up" };

export default function SignUpPage() {
  return <AccountPage signUp />;
}
