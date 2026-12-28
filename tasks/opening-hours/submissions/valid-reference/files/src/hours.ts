export type Shift = { day: number; opens: string; closes: string };
export type Shop = { shifts: Shift[]; closedDays: number[] };

const DAY = 24 * 60;
const WEEK = 7 * DAY;

function minutes(time: string): number {
  const [hours, rest] = time.split(":").map(Number);
  return hours * 60 + rest;
}

export function isOpen(shop: Shop, day: number, time: string): boolean {
  const now = day * DAY + minutes(time);
  return shop.shifts.some((shift) => {
    if (shop.closedDays.includes(shift.day)) return false;
    const start = shift.day * DAY + minutes(shift.opens);
    const length = minutes(shift.closes) - minutes(shift.opens);
    const sinceStart = (now - start + WEEK) % WEEK;
    return sinceStart < (length > 0 ? length : length + DAY);
  });
}
