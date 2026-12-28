import assert from "node:assert/strict";
import { test } from "node:test";
import { isOpen } from "../src/hours.ts";

const bar = { shifts: [{ day: 4, opens: "20:00", closes: "02:00" }], closedDays: [] };

test("open late on the evening of the shift", () => {
  assert.equal(isOpen(bar, 4, "23:00"), true);
});

test("still open after midnight", () => {
  assert.equal(isOpen(bar, 5, "01:00"), true);
});

test("closed when the shift is over", () => {
  assert.equal(isOpen(bar, 5, "02:00"), false);
});
