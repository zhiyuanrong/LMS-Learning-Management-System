"use client";

import Image from "next/image";
import { useState } from "react";

export function UserAvatar({ name, version, className, preview }: {
  name: string;
  version?: string | null;
  className?: string;
  preview?: string | null;
}) {
  const src = preview ?? (version ? `/api/avatars/${encodeURIComponent(version)}` : null);
  const [failed, setFailed] = useState<string | null>(null);
  const initials = name.trim().split(/\s+/).slice(0, 2)
    .map(part => Array.from(part)[0]?.toUpperCase()).join("") || "?";

  return (
    <span className={`${className ?? ""} user-avatar`} aria-hidden="true">
      {src && failed !== src
        ? <Image src={src} alt="" width={256} height={256} unoptimized
            className="user-avatar-image" onError={() => setFailed(src)} />
        : initials}
    </span>
  );
}
