import { test } from "node:test";
import assert from "node:assert/strict";
import { parseInlineContent } from "./inline-content.ts";

test("preserves the original exponentiation example", () => {
  const value = "For example 2 ** 3 ** 2 is 2 ** (3 ** 2), while (2 ** 3) ** 2 is 64.";
  assert.deepEqual(parseInlineContent(value), [{ kind: "text", value }]);
});

test("preserves compact and mixed-spacing exponentiation", () => {
  for (const value of ["2**3**2", "(2**3)**2", "2 **3** 2", "(-2)**3**2"]) {
    assert.deepEqual(parseInlineContent(value), [{ kind: "text", value }]);
  }
});

test("keeps highlighted concepts and inline code", () => {
  assert.deepEqual(parseInlineContent("A **power** uses `2 ** 3`."), [
    { kind: "text", value: "A " },
    { kind: "strong", value: "power" },
    { kind: "text", value: " uses " },
    { kind: "code", value: "2 ** 3" },
    { kind: "text", value: "." },
  ]);
});

test("preserves double-star kwargs and ordinary single stars", () => {
  const value = "Use **kwargs to collect keyword arguments and 3 * 4 to multiply.";
  assert.deepEqual(parseInlineContent(value), [{ kind: "text", value }]);
});

test("formatting survives next to a plain power expression", () => {
  assert.deepEqual(parseInlineContent("**Power.** 2 ** 3 ** 2 is 512."), [
    { kind: "strong", value: "Power." },
    { kind: "text", value: " 2 ** 3 ** 2 is 512." },
  ]);
});

test("highlights code syntax without showing Markdown or consuming Python stars", () => {
  assert.deepEqual(parseInlineContent("**`range(stop)`**, **`**kwargs`**, and **`2 ** 3`**."), [
    { kind: "strongCode", value: "range(stop)" },
    { kind: "text", value: ", " },
    { kind: "strongCode", value: "**kwargs" },
    { kind: "text", value: ", and " },
    { kind: "strongCode", value: "2 ** 3" },
    { kind: "text", value: "." },
  ]);
});
