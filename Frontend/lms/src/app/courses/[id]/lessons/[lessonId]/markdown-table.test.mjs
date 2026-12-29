import { test } from "node:test";
import assert from "node:assert/strict";
import { parseMarkdownTable } from "./markdown-table.ts";

test("truth table parses to actual header and rows", () => {
  const table = parseMarkdownTable(["| a | b | a and b |", "| --- | --- | --- |", "| False | True | False |"]);
  assert.deepEqual(table.headers, ["a", "b", "a and b"]);
  assert.deepEqual(table.rows, [["False", "True", "False"]]);
});
test("escaped pipe and code span remain single cells", () => {
  const table = parseMarkdownTable(["| Syntax | Meaning |", "| :---: | ---: |", "| a\\|b | `x|y` |"]);
  assert.deepEqual(table.rows, [["a|b", "`x|y`"]]);
  assert.deepEqual(table.alignments, ["center", "right"]);
});
test("plain prose and invalid tables are not treated as tables", () => {
  assert.equal(parseMarkdownTable(["Text | words", "| --- |"]), null);
  assert.equal(parseMarkdownTable(["| A | B |", "| --- | --- |", "| A |"]), null);
});

test("every table in the supplied ICS 31–33 course files parses", async () => {
  const { readFileSync } = await import("node:fs");
  const root = new URL("../../../../../../../../Backend/learning/course_content/", import.meta.url);
  let count = 0;
  for (const course of ["ics31", "ics32", "ics33"]) {
    const source = readFileSync(new URL(course + ".md", root), "utf8");
    let fenced = false;
    let rows = [];
    const flush = () => {
      if (!rows.length) return;
      assert.ok(parseMarkdownTable(rows), rows.join("\n"));
      rows = [];
      count++;
    };
    for (const line of source.split(/\r?\n/)) {
      if (line.startsWith("```")) {
        flush();
        fenced = !fenced;
      } else if (!fenced && line.startsWith("|")) {
        rows.push(line);
      } else {
        flush();
      }
    }
    flush();
  }
  assert.equal(count, 7);
});
