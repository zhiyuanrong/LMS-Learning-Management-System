// Capturing groups keep the existing prose / language / code triplet layout.
export function splitSectionBlocks(text: string): string[] {
  return text.split(/^```(python|bash|sql|text)\r?\n([\s\S]*?)\r?\n```[ \t]*$/gm);
}
