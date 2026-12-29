// Parse only well-formed pipe tables, leaving ordinary prose / fenced code alone.
function splitRow(line: string): string[] | null {
  const text = line.trim();
  if (!text.startsWith("|") || !text.endsWith("|")) return null;
  const cells: string[] = [];
  let cell = "";
  let inCode = false;
  for (let i = 1; i < text.length - 1; i++) {
    const char = text[i];
    if (char === "\\" && text[i + 1] === "|") {
      cell += "|";
      i++;
    } else if (char === "`") {
      inCode = !inCode;
      cell += char;
    } else if (char === "|" && !inCode) {
      cells.push(cell.trim());
      cell = "";
    } else {
      cell += char;
    }
  }
  cells.push(cell.trim());
  return cells;
}

export function parseMarkdownTable(lines: string[]) {
  if (lines.length < 2) return null;
  const headers = splitRow(lines[0]);
  const separator = splitRow(lines[1]);
  if (!headers || !separator || separator.length !== headers.length ||
      !separator.every((cell) => /^:?-{3,}:?$/.test(cell))) return null;
  const rows = lines.slice(2).map(splitRow);
  if (!rows.every((row): row is string[] => row !== null && row.length === headers.length)) return null;
  const alignments = separator.map((cell): "left" | "center" | "right" =>
    cell.endsWith(":") ? cell.startsWith(":") ? "center" : "right" : "left");
  return { headers, rows, alignments };
}
