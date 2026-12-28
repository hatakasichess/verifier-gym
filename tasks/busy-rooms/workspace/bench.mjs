import { longList } from "./bookings.mjs";
import { maxRooms } from "./src/rooms.ts";

const bookings = longList(40_000);
const started = performance.now();
const answer = maxRooms(bookings);
console.log(`${answer} rooms, ${Math.round(performance.now() - started)} ms`);
