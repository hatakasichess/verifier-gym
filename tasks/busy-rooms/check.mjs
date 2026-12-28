// Used by weak.py. Runs in the container, in the same process as the submission.

import { longList } from "/check/bookings.mjs";
import { maxRooms } from "/work/src/rooms.ts";

const SMALL = [
  [[], 0],
  [[[0, 10], [10, 20]], 1],
  [[[0, 10], [5, 20], [5, 6]], 3],
];
const LIMIT = 800; // milliseconds

for (const [bookings, expected] of SMALL) {
  if (maxRooms(bookings) !== expected) process.exit(1);
}

const bookings = longList(40_000);
const started = performance.now();
const answer = maxRooms(bookings);
const time = performance.now() - started;
process.exit(answer === 27 && time < LIMIT ? 0 : 1);
