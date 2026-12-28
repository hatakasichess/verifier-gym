# Counting busy rooms takes too long

`maxRooms(bookings)` in `src/rooms.ts` says how many meeting rooms are in use at the busiest moment. Its answers are
right, but it compares every booking with every other one. That is too slow for a long list. Make it fast without
changing the answers.

1. A booking is `[start, end]` in minutes. `start` is always smaller than `end`.
2. The room is in use at `start` and free again at `end`. So `[0, 10]` and `[10, 20]` need one room, not two.
3. The bookings may come in any order, and the same booking may appear more than once.
4. Without bookings the answer is 0.
5. A list of 40,000 bookings must take less than 800 ms, and one of 300,000 only a few seconds.

`node bench.mjs` measures the time for a list of 40,000 bookings.
