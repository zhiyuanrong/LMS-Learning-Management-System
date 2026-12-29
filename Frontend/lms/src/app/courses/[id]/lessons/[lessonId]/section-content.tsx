import styles from "../../course-detail.module.css";
import { CopyCode } from "./copy-code";
import { parseMarkdownTable } from "./markdown-table";

import { highlightedLine } from "@/components/python-highlight";

function CodeBlock({ code, language }: { code: string; language: string }) {
  return (
    <div className={styles.codeBlock}>
      <div className={styles.codeHeader}>
        <span>{language === "python" ? "Python" : "Terminal"}</span>
        <CopyCode code={code} />
      </div>
      <pre className={styles.codeBody} tabIndex={0}><code>
        {code.split("\n").map((line, index) => (
          <span className={styles.codeLine} key={index}>
            <span className={styles.lineNumber} aria-hidden="true">{index + 1}</span>
            <span>{(language === "python" ? highlightedLine(line) : line) || "\u00a0"}</span>
          </span>
        ))}
      </code></pre>
    </div>
  );
}

function inlineText(text: string) {
  return text.split(/(\*\*[^*\n]+\*\*|`[^`\n]+`)/g).map((part, index) => {
    if (part.startsWith("**") && part.endsWith("**")) return <strong className={styles.keyTerm} key={index}>{part.slice(2, -2)}</strong>;
    if (part.length > 2 && part.startsWith("`") && part.endsWith("`")) {
      return <code className={styles.inlineCode} key={index}>{part.slice(1, -1)}</code>;
    }
    return part;
  });
}

export function SectionContent({ text }: { text: string }) {
  const blocks = text.split(/^```(python|bash|text)\r?\n([\s\S]*?)\r?\n```[ \t]*$/gm);
  return blocks.map((block, index) => {
    if (index % 3 === 1) {
      const content = blocks[index + 1];
      if (block === "text") {
        return (
          <details key={index} className={styles.expectedOutput}>
              <summary>Expected output</summary>
              <pre><samp>{content}</samp></pre>
            </details>
        );
      }
      return <CodeBlock key={index} language={block} code={content} />;
    }
    if (index % 3 === 2 || !block.trim()) return null;

    return block.trim().split(/\r?\n\r?\n+/).map((paragraph, paragraphIndex) => {
      const lines = paragraph.split(/\r?\n/);
      const table = parseMarkdownTable(lines);
      if (table) {
        return (
          <div className={styles.tableScroll} key={`${index}-${paragraphIndex}`} tabIndex={0} role="region" aria-label="Lesson table">
            <table className={styles.lessonTable}>
              <thead><tr>{table.headers.map((cell, column) =>
                <th scope="col" key={column} style={{ textAlign: table.alignments[column] }}>{inlineText(cell)}</th>
              )}</tr></thead>
              <tbody>{table.rows.map((row, rowIndex) =>
                <tr key={rowIndex}>{row.map((cell, column) =>
                  <td key={column} style={{ textAlign: table.alignments[column] }}>{inlineText(cell)}</td>
                )}</tr>
              )}</tbody>
            </table>
          </div>
        );
      }
      if (lines.length === 1 && paragraph.startsWith("## ")) {
        return <h3 className={styles.sectionSubheading} key={`${index}-${paragraphIndex}`}>{inlineText(paragraph.slice(3))}</h3>;
      }
      if (lines.length === 1 && paragraph.startsWith("### ")) {
        return <h3 className={styles.sectionSubheading} key={`${index}-${paragraphIndex}`}>{inlineText(paragraph.slice(4))}</h3>;
      }
      if (lines.length === 1 && paragraph.startsWith("#### ")) {
        return <h4 className={styles.sectionMinorHeading} key={`${index}-${paragraphIndex}`}>{inlineText(paragraph.slice(5))}</h4>;
      }
      if (lines.every((line) => line.startsWith("- "))) {
        return (
          <ul className={styles.sectionList} key={`${index}-${paragraphIndex}`}>
            {lines.map((line, lineIndex) => <li key={lineIndex}>{inlineText(line.slice(2))}</li>)}
          </ul>
        );
      }
      if (lines.every((line) => /^\d+\. /.test(line))) {
        return (
          <ol className={styles.sectionOrderedList} key={`${index}-${paragraphIndex}`}>
            {lines.map((line, lineIndex) => <li key={lineIndex}>{inlineText(line.replace(/^\d+\. /, ""))}</li>)}
          </ol>
        );
      }
      return <p className={styles.sectionText} key={`${index}-${paragraphIndex}`}>{inlineText(paragraph)}</p>;
    });
  });
}
