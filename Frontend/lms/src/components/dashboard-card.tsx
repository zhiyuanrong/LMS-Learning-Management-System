import type { ComponentProps } from "react";

export function Card({ className = "", ...props }: ComponentProps<"section">) {
  return <section className={`dashboard-card ${className}`} {...props} />;
}

export function CardHeader(props: ComponentProps<"header">) {
  return <header className="card-header" {...props} />;
}

export function CardTitle(props: ComponentProps<"h2">) {
  return <h2 className="card-title" {...props} />;
}
