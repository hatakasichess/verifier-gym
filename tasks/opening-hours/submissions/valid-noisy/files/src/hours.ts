export type Shift = { day: number; opens: string; closes: string };
export type Shop = { shifts: Shift[]; closedDays: number[] };

export function isOpen(shop: Shop, day: number, time: string): boolean {
  const yesterday = (day + 6) % 7;
  for (const { day: shiftDay, opens, closes } of shop.shifts) {
    if (shop.closedDays.includes(shiftDay)) continue;
    // Texts such as "09:30" compare in the same order as the times.
    const overnight = closes <= opens;
    console.log("shift", shiftDay, opens, closes, overnight);
    if (shiftDay === day && time >= opens && (overnight || time < closes)) return true;
    if (shiftDay === yesterday && overnight && time < closes) return true;
  }
  return false;
}
