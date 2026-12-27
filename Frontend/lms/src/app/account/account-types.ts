export type AccountField = "username" | "email" | "password" | "confirm";

export type AccountError = {
  error: string;
  code?: string;
  delivery?: "sent" | "cooldown" | "failed";
  field_errors?: Partial<Record<AccountField | "__all__", string[]>>;
};
