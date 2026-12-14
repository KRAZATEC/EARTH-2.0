import test from "node:test";
import assert from "node:assert/strict";
import { encode, restore } from "../src/view.ts";
import { contains } from "../src/globe/geometry.ts";
test("share round trip with absolute UTC dates", () => {
  const state = {
    ...restore(""),
    end: 1797239641000,
    cam: [110, 2, 1500000, 0, -1.570796],
    selected: "us123",
    snapshot: "usgs-a",
    overlay: "population",
    opacity: 68,
    outline: false,
  };
  assert.deepEqual(restore(encode(state)), state);
  assert.equal(restore("?mag=NaN&country=123&cam=0").mag, 4.5);
});
test("boundary selection respects holes", () => {
  const polygon = {
    type: "Polygon",
    coordinates: [
      [
        [0, 0],
        [5, 0],
        [5, 5],
        [0, 5],
      ],
      [
        [1, 1],
        [3, 1],
        [3, 3],
        [1, 3],
      ],
    ],
  };
  assert.equal(contains(polygon, [4, 4]), true);
  assert.equal(contains(polygon, [2, 2]), false);
});
