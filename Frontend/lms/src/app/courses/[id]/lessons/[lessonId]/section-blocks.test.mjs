import assert from "node:assert/strict";
import test from "node:test";
import { splitSectionBlocks } from "./section-blocks.ts";

test("SQL examples are code blocks, not raw backtick prose", () => {
  const blocks = splitSectionBlocks("Query:\n\n```sql\nSELECT 1;\n```\n\n```text\n1\n```");
  assert.deepEqual(blocks, ["Query:\n\n", "sql", "SELECT 1;", "\n\n", "text", "1", ""]);
});
test("Python and terminal blocks still parse", () => {
  assert.deepEqual(splitSectionBlocks("```python\nprint(1)\n```\n```bash\npython hi.py\n```"),
    ["", "python", "print(1)", "\n", "bash", "python hi.py", ""]);
});
