# The ledger command prints wrong sums

`node src/ledger.ts` reads a ledger from standard input and prints the sum of each category. Make it follow these
rules.

A line is `DATE CATEGORY AMOUNT NOTE`, for example `2026-03-01 food 12.50 lunch with Bek`.

1. The parts are separated by one or more spaces. The note may be missing and may have several words. Ignore it.
2. Ignore empty lines and lines that start with `#`.
3. Capital letters in a category make no difference. Print the category in small letters.
4. An amount has at most two digits after the point: `12.50`, `7.5` or `3`. A minus means a refund, which lowers
   the sum.
5. Print one line per category, `CATEGORY SUM`, in alphabetical order. Leave out a category whose sum is zero.
6. Print `TOTAL SUM` last, also when it is zero.
7. Every sum has exactly two digits after the point, for example `-0.50`. Every line ends with a line break.

`examples` has three ledgers (`.in`) and what the command must print for them (`.out`).
