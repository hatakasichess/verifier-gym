// A long list of bookings that is the same on every run.
export function longList(count) {
  let state = 1;
  const next = (limit) => (state = (state * 48271) % 2147483647) % limit;
  return Array.from({ length: count }, () => {
    const start = next(1_000_000);
    return [start, start + 1 + next(600)];
  });
}
