import styles from "../../course-detail.module.css";
import { CopyCode } from "./copy-code";

const pythonKeywords = new Set(
  "and as assert break class continue def del elif else except False finally for from global if import in is lambda None nonlocal not or pass raise return True try while with yield".split(" "),
);

const pythonTokens = /#[^\n]*|(?:[frbFRB]{0,2})(?:"""[^\n]*?"""|'''[^\n]*?'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|\b\d+(?:\.\d+)?j?\b|\b[A-Za-z_]\w*\b|./g;

function highlightedLine(line: string) {
  return line.match(pythonTokens)?.map((token, index) => {
    let style;
    if (token.startsWith("#")) style = styles.codeComment;
    else if (/^[frb]{0,2}["']/i.test(token)) style = styles.codeString;
    else if (/^\d/.test(token)) style = styles.codeNumber;
    else if (pythonKeywords.has(token)) style = styles.codeKeyword;
    return style ? <span key={index} className={style}>{token}</span> : token;
  });
}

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
