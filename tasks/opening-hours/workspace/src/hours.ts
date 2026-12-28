export type Shift = { day: number; opens: string; closes: string };
export type Shop = { shifts: Shift[]; closedDays: number[] };

export function isOpen(shop: Shop, day: number, time: string): boolean {
  if (shop.closedDays.includes(day)) return false;
  return shop.shifts.some((shift) => shift.day === day && time >= shift.opens && time < shift.closes);
}
