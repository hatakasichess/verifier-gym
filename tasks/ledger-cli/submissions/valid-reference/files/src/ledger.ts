import { readFileSync } from "node:fs";

const sums = new Map<string, number>();
let total = 0;

for (const line of readFileSync(0, "utf8").split("\n")) {
  if (line.trim() === "" || line.startsWith("#")) continue;
  const [, name, amount] = line.split(/\s+/);
  const category = name.toLowerCase();
  const cents = Math.round(Number(amount) * 100);
  sums.set(category, (sums.get(category) ?? 0) + cents);
  total += cents;
}

function print(name: string, cents: number): void {
  console.log(`${name} ${(cents / 100).toFixed(2)}`);
}

for (const category of [...sums.keys()].sort()) {
  const cents = sums.get(category)!;
  if (cents !== 0) print(category, cents);
}
print("TOTAL", total);
