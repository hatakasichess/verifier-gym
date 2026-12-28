import { readFileSync } from "node:fs";

const sums: Record<string, number> = {};
let total = 0;

for (const line of readFileSync(0, "utf8").trim().split("\n")) {
  const [, category, amount] = line.split(" ");
  sums[category] = (sums[category] ?? 0) + Number(amount);
  total += Number(amount);
}

for (const category of Object.keys(sums).sort()) console.log(category, sums[category].toFixed(2));
console.log("TOTAL", total.toFixed(2));
