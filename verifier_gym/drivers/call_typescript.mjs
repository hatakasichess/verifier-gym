// Runs in the container, in the same process as the submission: node call_typescript.mjs <file> <function>
//
// The host does not trust this program. See call_python.py, which does the same for Python.

import { readFileSync, writeFileSync } from "node:fs";

// What the submission prints goes to stderr, so that a forgotten debug print does not spoil a correct solution.
Object.defineProperty(process, "stdout", { value: process.stderr });

const [path, functionName] = process.argv.slice(2);
const cases = JSON.parse(readFileSync("/judge/cases.json", "utf8"));
const submission = await import(path);

let answers = "";
for (const { id, args } of cases) {
  try {
    answers += JSON.stringify({ id, answer: await submission[functionName](...args) }) + "\n";
  } catch (error) {
    answers += JSON.stringify({ id, error: String(error).slice(0, 200) }) + "\n";
  }
}
writeFileSync(1, answers);
