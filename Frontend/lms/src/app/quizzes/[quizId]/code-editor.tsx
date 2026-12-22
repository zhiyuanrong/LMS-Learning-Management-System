"use client";

import { useRef, type KeyboardEvent } from "react";
import codeStyles from "../../courses/[id]/course-detail.module.css";
import styles from "./quiz.module.css";
import { highlightedLine } from "@/components/python-highlight";
import { CopyCode } from "../../courses/[id]/lessons/[lessonId]/copy-code";

export function CodeEditor({ id, value, starter, onChange }: {
  id: number; value: string; starter: string; onChange: (next: string) => void;
}) {
  const input = useRef<HTMLTextAreaElement>(null);
  const display = useRef<HTMLPreElement>(null);
  const gutter = useRef<HTMLDivElement>(null);
  const lines = value.split("\n");

  function syncScroll() {
    if (!input.current) return;
    if (display.current) {
      display.current.scrollTop = input.current.scrollTop;
      display.current.scrollLeft = input.current.scrollLeft;
    }
    if (gutter.current) gutter.current.scrollTop = input.current.scrollTop;
  }

  function edit(event: KeyboardEvent<HTMLTextAreaElement>) {
    const field = event.currentTarget;
    // Shift+Tab remains available to leave the editor with the keyboard.
    if ((event.key !== "Tab" && event.key !== "Enter") || event.shiftKey || event.ctrlKey || event.metaKey || event.altKey) return;
    event.preventDefault();
    const start = field.selectionStart;
    const end = field.selectionEnd;
    const before = value.slice(0, start);
    const line = before.slice(before.lastIndexOf("\n") + 1);
    const indent = line.match(/^\s*/)?.[0] ?? "";
    const insertion = event.key === "Tab" ? "    " : "\n" + indent + (line.trimEnd().endsWith(":") ? "    " : "");
    if (value.length - (end - start) + insertion.length > 12000) return;
    const next = before + insertion + value.slice(end);
    onChange(next);
    requestAnimationFrame(() => {
      field.setSelectionRange(start + insertion.length, start + insertion.length);
      syncScroll();
    });
  }

  return (
    <div className={`${codeStyles.codeBlock} ${styles.editor}`}>
      <div className={codeStyles.codeHeader}>
        <span>Python</span>
        <div className={styles.editorTools}>
          <button type="button" className={codeStyles.copyCode} onClick={() => onChange(starter)}>Reset</button>
          <CopyCode code={value} />
        </div>
      </div>
      <div className={styles.editorBody} style={{ height: `${Math.max(8, Math.min(20, lines.length + 2)) * 1.65 * .9 + 1.3}rem` }}>
        <div ref={gutter} className={styles.editorGutter} aria-hidden="true">
          {lines.map((_, index) => <div key={index}>{index + 1}</div>)}
        </div>
        <div className={styles.editorPane}>
          <pre ref={display} className={styles.editorHighlight} aria-hidden="true">
            {lines.map((line, index) => <span className={styles.editorLine} key={index}>{highlightedLine(line) || "\u00a0"}</span>)}
          </pre>
          <textarea
            ref={input}
            name={String(id)}
            aria-label="Python code"
            aria-describedby={`editor-help-${id}`}
            wrap="off"
            spellCheck={false}
            autoCapitalize="off"
            autoCorrect="off"
            maxLength={12000}
            value={value}
            onScroll={syncScroll}
            onKeyDown={edit}
            onChange={(event) => onChange(event.target.value)}
            className={styles.editorInput}
          />
        </div>
      </div>
      <div className={styles.editorHelp} id={`editor-help-${id}`}>Tab to indent · Shift+Tab to leave · Unanswered code is allowed</div>
    </div>
  );
}
