// Keep in sync with the corresponding policy pages and Django accounts/legal.py.
export const TERMS_VERSION = "2026-12-29";
export const PRIVACY_VERSION = "2026-12-29";

export type LegalAcceptance = {
  accepted: boolean;
  termsVersion: string;
  privacyVersion: string;
};
