import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const read = (path) => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const data = read("../src/data/closed-loop.json");
const holm = read(`../../${data.holm}`);

test("both lanes are shown, Lane P first", () => {
  assert.deepEqual(data.lanes.map(({ lane }) => lane), ["P", "T"]);
});

for (const lane of data.lanes) {
  const score = read(`../../${lane.source}`);

  test(`Lane ${lane.lane}: every version's drives and failures match the score`, () => {
    assert.equal(lane.lane, score.lane);
    assert.equal(lane.routes, score.targeted_routes);
    assert.equal(data.draws, score.draws);
    assert.deepEqual(lane.arms.map(({ id, name }) => [id, name]), [
      ["A0", "Released model"], ["A1", "Generic data"], ["A2", "Caption-targeted"], ["A3", "Hazard-targeted"],
    ]);
    for (const arm of lane.arms) {
      assert.equal(arm.rollouts, score.arms[arm.id].rollouts, arm.id);
      assert.equal(arm.failures, score.arms[arm.id].failures, arm.id);
      assert.equal(arm.rollouts, lane.routes * lane.seeds, arm.id);
    }
  });

  test(`Lane ${lane.lane}: each comparison matches its line in the score`, () => {
    assert.deepEqual(lane.comparisons.map(({ id, arm, role }) => [id, arm, role]), [
      ["H1", "A2", "primary"], ["A3_vs_A0", "A3", "descriptive"], ["A1_vs_A0", "A1", "descriptive"],
    ]);
    const source = { H1: score.H1, ...score.descriptive };
    for (const row of lane.comparisons) {
      const scored = source[row.id];
      assert.equal(row.estimate, scored.estimate, row.id);
      assert.deepEqual(row.ci95, scored.ci95, row.id);
      assert.equal(row.p, scored.p_one_sided, row.id);
    }
  });

  test(`Lane ${lane.lane}: the Holm decision matches holm.json`, () => {
    assert.equal(lane.h1Level, holm[lane.lane].H1_level);
    assert.equal(lane.h1Passes, holm[lane.lane].H1_passes);
    assert.equal(lane.h1Passes, false);
  });

  test(`Lane ${lane.lane}: infraction counts match the released model's`, () => {
    const infractions = score.arms.A0.infractions;
    assert.equal(lane.layoutCollisions, infractions.collisions_layout);
    assert.equal(lane.infractions, Object.values(infractions).reduce((sum, count) => sum + count, 0));
  });
}
