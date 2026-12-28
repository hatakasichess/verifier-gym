export type Booking = [start: number, end: number];

export function maxRooms(bookings: Booking[]): number {
  let most = 0;
  for (const [moment] of bookings) {
    let inUse = 0;
    for (const booking of bookings) {
      if (booking[0] <= moment && moment < booking[1]) inUse += 1;
    }
    most = Math.max(most, inUse);
  }
  return most;
}
