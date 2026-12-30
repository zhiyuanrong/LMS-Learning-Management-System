export type InlinePart = { kind: "text" | "code" | "strong" | "strongCode"; value: string };

// A bold delimiter must touch its content, not be separated by spaces like
// Python's exponentiation operator. Do not open beside an operand or close
// immediately before an alphanumeric operand, so 2**3**2 also stays literal.
export function parseInlineContent(text: string): InlinePart[] {
  const parts: InlinePart[] = [];
  const pattern = /\*\*`[^`\n]+`\*\*|`[^`\n]+`|(?<![\p{L}\p{N}_\)\]\}*])\*\*(?![\s*])[^*\n]+?(?<![\s*])\*\*(?![\p{L}\p{N}_*])/gu;
  let end = 0;
  for (const match of text.matchAll(pattern)) {
    const index = match.index;
    const value = match[0];
    // Ambiguous mixed spacing, e.g. 2 **3** 2: numeric operands on both
    // sides mean this is an exponent chain, not a highlighted concept.
    if (value.startsWith("**") && /^[+-]?\d+(?:\.\d+)?$/.test(value.slice(2, -2))
        && /[\d)\]}]\s*$/.test(text.slice(0, index))
        && /^\s*[+-]?\d/.test(text.slice(index + value.length))) continue;
    if (index > end) parts.push({ kind: "text", value: text.slice(end, index) });
    parts.push(value.startsWith("**`")
      ? { kind: "strongCode", value: value.slice(3, -3) }
      : value.startsWith("`")
      ? { kind: "code", value: value.slice(1, -1) }
      : { kind: "strong", value: value.slice(2, -2) });
    end = index + value.length;
  }
  if (end < text.length) parts.push({ kind: "text", value: text.slice(end) });
  return parts;
}
