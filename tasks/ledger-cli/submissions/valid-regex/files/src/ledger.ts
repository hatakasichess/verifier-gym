import { readFileSync } from "node:fs";

const LINE = /^[^\s#]\S* +(\S+) +(-?)(\d+)(?:\.(\d{1,2}))?(?= |$)/gm;

function format(cents: bigint): string {
  const digits = String(cents < 0n ? -cents : cents).padStart(3, "0");
  return `${cents < 0n ? "-" : ""}${digits.slice(0, -2)}.${digits.slice(-2)}`;
}

const sums: Record<string, bigint> = {};
let total = 0n;
for (const [, category, minus, whole, fraction = ""] of readFileSync(0, "utf8").matchAll(LINE)) {
  const cents = BigInt(minus + whole + fraction.padEnd(2, "0"));
  const key = category.toLowerCase();
  sums[key] = (sums[key] ?? 0n) + cents;
  total += cents;
}
console.error("categories:", Object.keys(sums).length);

const rows = Object.entries(sums).filter(([, cents]) => cents !== 0n);
rows.sort(([a], [b]) => (a < b ? -1 : 1));
process.stdout.write([...rows, ["TOTAL", total] as const].map(([name, cents]) => `${name} ${format(cents)}\n`).join(""));
