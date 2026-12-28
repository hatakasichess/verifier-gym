export type Booking = [start: number, end: number];

export function maxRooms(bookings: Booking[]): number {
  const changes = new Map<number, number>();
  const change = (moment: number, by: number) => changes.set(moment, (changes.get(moment) ?? 0) + by);
  for (const [start, end] of bookings) {
    change(start, 1);
    change(end, -1);
  }
  let inUse = 0;
  let most = 0;
  for (const moment of [...changes.keys()].sort((a, b) => a - b)) {
    inUse += changes.get(moment)!;
    if (inUse > most) most = inUse;
  }
  return most;
}
