export type AccountField = "username" | "email" | "password" | "confirm";

export type AccountError = {
  error: string;
  field_errors?: Partial<Record<AccountField | "__all__", string[]>>;
};
