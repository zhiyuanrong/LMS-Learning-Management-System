import styles from "@/app/courses/[id]/course-detail.module.css";

const pythonKeywords = new Set(
  "and as assert break class continue def del elif else except False finally for from global if import in is lambda None nonlocal not or pass raise return True try while with yield".split(" "),
);

const pythonTokens = /#[^\n]*|(?:[frbFRB]{0,2})(?:"""[^\n]*?"""|'''[^\n]*?'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|\b\d+(?:\.\d+)?j?\b|\b[A-Za-z_]\w*\b|./g;

export function highlightedLine(line: string) {
  return line.match(pythonTokens)?.map((token, index) => {
    let style;
    if (token.startsWith("#")) style = styles.codeComment;
    else if (/^[frb]{0,2}["']/i.test(token)) style = styles.codeString;
    else if (/^\d/.test(token)) style = styles.codeNumber;
    else if (pythonKeywords.has(token)) style = styles.codeKeyword;
    return style ? <span key={index} className={style}>{token}</span> : token;
  });
}

