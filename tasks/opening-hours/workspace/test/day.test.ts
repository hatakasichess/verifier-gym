import assert from "node:assert/strict";
import { test } from "node:test";
import { isOpen } from "../src/hours.ts";

const bakery = { shifts: [{ day: 0, opens: "07:00", closes: "15:00" }], closedDays: [] };

test("open during the shift", () => {
  assert.equal(isOpen(bakery, 0, "07:00"), true);
  assert.equal(isOpen(bakery, 0, "14:59"), true);
});

test("closed before and after the shift", () => {
  assert.equal(isOpen(bakery, 0, "06:59"), false);
  assert.equal(isOpen(bakery, 0, "15:00"), false);
});

test("closed on a day without shifts", () => {
  assert.equal(isOpen(bakery, 1, "10:00"), false);
});
