export type Booking = [start: number, end: number];

export function maxRooms(bookings: Booking[]): number {
  const starts = Float64Array.from(bookings, ([start]) => start).sort();
  const ends = Float64Array.from(bookings, ([, end]) => end).sort();
  let most = 0;
  let ended = 0;
  for (let started = 0; started < starts.length; started += 1) {
    while (ends[ended] <= starts[started]) ended += 1;
    most = Math.max(most, started + 1 - ended);
  }
  return most;
}
