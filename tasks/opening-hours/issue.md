# The shop looks closed at night

`isOpen(shop, day, time)` in `src/hours.ts` says whether a shop is open. Bars and night shops are shown as closed
when they are open. Make the function follow these rules.

Days are numbers from 0 (Monday) to 6 (Sunday). Times are texts such as `"09:30"`, on a 24-hour clock.

1. A shift `{ day, opens, closes }` starts on `day` at `opens`. The shop is open at `opens` and no longer open at
   `closes`.
2. If `closes` is earlier than `opens`, the shift ends on the next day. The day after Sunday is Monday.
3. If `closes` is the same as `opens`, the shift lasts 24 hours.
4. `closes` may be `"24:00"`, the end of the same day. `opens` and `time` are never `"24:00"`.
5. A day may have several shifts, or none. The shop is open if any shift covers the moment.
6. A shift that starts on one of the `closedDays` does not take place. A shift that started the day before still
   runs to its end, even into a closed day.

Example: with a shift on Friday (4) from `"20:00"` to `"02:00"`, the shop is open on Saturday (5) at `"01:00"`.
It is still open then if Saturday is a closed day, but not if Friday is.

The tests are run with `node --test "test/*.test.ts"`. Node runs TypeScript files directly; there is nothing to
install.
