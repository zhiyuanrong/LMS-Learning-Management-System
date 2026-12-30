"use client";

import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import Script from "next/script";
import { useRouter } from "next/navigation";
import { beginGoogleSignIn, submitGoogleSignIn } from "./actions";
import { AccountForm } from "./account-form";
import { LegalAcceptanceLine } from "./legal-acceptance";
import { TERMS_VERSION, PRIVACY_VERSION } from "./legal-versions";
import { UsernameFeedback, useUsernameAvailability, usernameBlocked } from "./username-availability";
import styles from "./account.module.css";

type GoogleIdentity = {
  initialize: (options: {
    client_id: string;
    nonce: string;
    ux_mode: "popup";
    callback: (result: { credential?: string }) => void;
  }) => void;
  renderButton: (element: HTMLElement, options: {
    theme: "outline" | "filled_black";
    size: "large";
    text: "continue_with";
    width: number;
  }) => void;
};

const clientId = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID;
type Stage = "choose" | "link" | null;

export function GoogleAccount({ signUp }: { signUp: boolean }) {
  const router = useRouter();
  const host = useRef<HTMLDivElement>(null);
  const loaded = useRef(false);
  const identityRef = useRef<GoogleIdentity | null>(null);
  const renderedStyle = useRef("");
  const busy = useRef(false);
  const token = useRef("");
  const [stage, setStage] = useState<Stage>(null);
  const [accepted, setAccepted] = useState(false);
  // The GIS callback is registered once; the ref tracks the current checkbox.
  const acceptedRef = useRef(false);
  function changeAcceptance(value: boolean) {
    acceptedRef.current = value;
    setAccepted(value);
  }
  const [pending, setPending] = useState(false);
  const [ready, setReady] = useState(false);
  const [restart, setRestart] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [usernameError, setUsernameError] = useState("");
  const availability = useUsernameAvailability(username, false, stage === "choose");

  // Google owns the iframe; choose its supported theme instead of recoloring its contents.
  const renderGoogleButton = useCallback(() => {
    const identity = identityRef.current;
    const element = host.current;
    if (!identity || !element || !element.clientWidth) return;
    const preference = document.documentElement.dataset.theme;
    const dark = preference === "dark" ||
      (!preference && window.matchMedia("(prefers-color-scheme: dark)").matches);
    const theme = dark ? "filled_black" : "outline";
    const width = Math.min(400, element.clientWidth);
    const style = `${theme}:${width}`;
    if (renderedStyle.current === style) return;
    try {
      element.replaceChildren();
      identity.renderButton(element, { theme, size: "large", text: "continue_with", width });
      renderedStyle.current = style;
      setReady(true);
    } catch {
      identityRef.current = null;
      setReady(false);
      setError("Google sign-in could not load. You can still sign in with email.");
      setRestart(true);
    }
  }, []);

  useEffect(() => {
    if (!clientId) return;
    const root = document.documentElement;
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const themeObserver = new MutationObserver(renderGoogleButton);
    themeObserver.observe(root, { attributes: true, attributeFilter: ["data-theme"] });
    media.addEventListener("change", renderGoogleButton);
    const sizeObserver = new ResizeObserver(renderGoogleButton);
    if (host.current) sizeObserver.observe(host.current);
    return () => {
      themeObserver.disconnect();
      media.removeEventListener("change", renderGoogleButton);
      sizeObserver.disconnect();
    };
  }, [renderGoogleButton]);

  async function send(credential: string, name?: string, existingPassword?: string) {
    if (busy.current || !acceptedRef.current) return;
    busy.current = true;
    setPending(true);
    setError("");
    setUsernameError("");
    try {
      const result = await submitGoogleSignIn(credential, name, existingPassword, {
        accepted: acceptedRef.current, termsVersion: TERMS_VERSION, privacyVersion: PRIVACY_VERSION,
      });
      if (!result) {
        token.current = "";
        router.replace("/profile");
        router.refresh();
        return;
      }
      if (result.code === "google_username_required") {
        setStage("choose");
        return;
      }
      if (result.code === "google_link_required") {
        setStage("link");
        if (existingPassword) setError(result.error);
        return;
      }
      if (result.field_errors?.username) {
        setUsernameError(result.field_errors.username.join(" "));
        return;
      }
      setError(result.error);
      if (result.code === "google_restart") {
        token.current = "";
        setStage(null);
        setRestart(true);
      }
    } catch {
      setError("Google sign-in could not finish. Please try again.");
      setRestart(true);
      token.current = "";
      setStage(null);
    } finally {
      setPassword("");
      busy.current = false;
      setPending(false);
    }
  }

  async function initialize() {
    identityRef.current = null;
    renderedStyle.current = "";
    setReady(false);
    setRestart(false);
    setError("");
    try {
      const identity = (window as Window & { google?: { accounts: { id: GoogleIdentity } } }).google?.accounts.id;
      if (!identity || !host.current || !clientId) throw new Error();
      const nonce = await beginGoogleSignIn();
      if (!nonce || !host.current) throw new Error();
      identity.initialize({
        client_id: clientId,
        nonce,
        ux_mode: "popup",
        callback: ({ credential }) => {
          if (!credential || busy.current || !acceptedRef.current) return;
          token.current = credential;
          void send(credential);
        },
      });
      identityRef.current = identity;
      renderGoogleButton();
    } catch {
      setError("Google sign-in could not load. You can still sign in with email.");
      setRestart(true);
    }
  }

  function cancel() {
    token.current = "";
    setStage(null);
    setPassword("");
    setUsername("");
    setUsernameError("");
    void initialize();
  }

  function finish(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!acceptedRef.current) return;
    if (!token.current) { cancel(); return; }
    void send(token.current, stage === "choose" ? username : undefined, stage === "link" ? password : undefined);
  }

  const form = <AccountForm signUp={signUp} accepted={accepted} onAcceptanceChange={changeAcceptance} />;
  if (!clientId) return form;

  return (
    <>
      <Script src="https://accounts.google.com/gsi/client" strategy="afterInteractive" onReady={() => {
        if (!loaded.current) { loaded.current = true; void initialize(); }
      }} onError={() => { setError("Google sign-in is unavailable. You can still sign in with email."); setRestart(true); }} />
      {!stage && form}
      <div className={styles.googleSection} hidden={!!stage}>
        <div className={styles.googleDivider}><span>or</span></div>
        <div ref={host} className={styles.googleButton} aria-label={signUp ? "Register with Google" : "Sign in with Google"} hidden={restart} inert={!accepted || pending} aria-disabled={!accepted || pending} data-disabled={!accepted || pending ? "true" : undefined} />
        {!ready && !restart && <p className={styles.switch} role="status">Loading Google sign-in…</p>}
        {pending && <p className={styles.switch} role="status">Checking your Google account…</p>}
        {!stage && error && <p role="alert" className={styles.error}>{error}</p>}
        {restart && <button type="button" className={styles.googleRetry} onClick={() => window.location.reload()}>Try Google again</button>}
      </div>
      {stage && <form onSubmit={finish} className={styles.form}>
        <p className={styles.notice}>{stage === "choose"
          ? "Choose a unique username to complete your Google registration."
          : "An account already uses this email. Confirm your existing 999 HUB password to link Google and keep your progress."}</p>
        {stage === "choose" ? <div className={styles.field}>
          <label htmlFor="google-username">Username</label>
          <input id="google-username" autoComplete="username" required maxLength={150} value={username} readOnly={pending}
            onChange={event => { setUsername(event.target.value); setUsernameError(""); }}
            aria-describedby="google-username-feedback" aria-invalid={!!usernameError || ["taken", "invalid"].includes(availability.status)} />
          <UsernameFeedback id="google-username-feedback" availability={availability} error={usernameError} />
        </div> : <div className={styles.field}>
          <label htmlFor="google-password">Current password</label>
          <input id="google-password" type="password" autoComplete="current-password" required maxLength={256} value={password} readOnly={pending}
            onChange={event => setPassword(event.target.value)} />
        </div>}
        {error && <p role="alert" className={styles.error}>{error}</p>}
        <LegalAcceptanceLine accepted={accepted} onChange={changeAcceptance} disabled={pending} />
        <button type="submit" disabled={pending || !accepted || (stage === "choose" && (usernameBlocked(availability) || !!usernameError))}>
          {pending ? "Please wait…" : stage === "choose" ? "Create account" : "Link Google account"}
        </button>
        <button type="button" disabled={pending} onClick={cancel} className={styles.googleCancel}>Cancel</button>
      </form>}
    </>
  );
}
