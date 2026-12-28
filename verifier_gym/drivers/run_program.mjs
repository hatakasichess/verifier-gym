// Runs in the container: node run_program.mjs <file>
//
// For tasks whose answer is a command-line program. Starts it once per case, with the case's text on standard
// input. The answer is what the program prints.

import { spawnSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";

const [path] = process.argv.slice(2);
const cases = JSON.parse(readFileSync("/judge/cases.json", "utf8"));

let answers = "";
for (const { id, args } of cases) {
  const { stdout } = spawnSync(process.execPath, [path], { input: args[0], encoding: "utf8", timeout: 10_000 });
  answers += JSON.stringify({ id, answer: stdout }) + "\n";
}
writeFileSync(1, answers);
