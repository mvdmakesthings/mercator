/** TypeScript code using 'unknown' type (safer than any). */

function processUnknown(data: unknown): unknown {
  return data;
}

function safeUnknown(x: number, y: unknown): string {
  return String(y);
}
