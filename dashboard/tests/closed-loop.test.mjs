import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const read = (path) => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const data = read("../src/data/closed-loop.json");
const score = read(`../../${data.source}`);

test("every version's drives and failures match the Lane P score", () => {
  assert.equal(data.lane, score.lane);
  assert.equal(data.routes, score.targeted_routes);
  assert.equal(data.draws, score.draws);
  assert.deepEqual(data.arms.map(({ id, name }) => [id, name]), [
    ["A0", "Released model"], ["A1", "Generic data"], ["A2", "Caption-targeted"], ["A3", "Hazard-targeted"],
  ]);
  for (const arm of data.arms) {
    assert.equal(arm.rollouts, score.arms[arm.id].rollouts, arm.id);
    assert.equal(arm.failures, score.arms[arm.id].failures, arm.id);
    assert.equal(arm.rollouts, data.routes * data.seeds, arm.id);
  }
});

test("each comparison names the arm the score compares", () => {
  assert.deepEqual(data.comparisons.map(({ id, arm, name, role }) => [id, arm, name, role]), [
    ["H1", "A2", "Caption-targeted", "primary"],
    ["A3_vs_A0", "A3", "Hazard-targeted", "descriptive"],
    ["A1_vs_A0", "A1", "Generic data", "descriptive"],
  ]);
});

test("every comparison matches its line in the score", () => {
  const source = { H1: score.H1, ...score.descriptive };
  for (const row of data.comparisons) {
    const scored = source[row.id];
    assert.equal(row.estimate, scored.estimate, row.id);
    assert.deepEqual(row.ci95, scored.ci95, row.id);
    assert.equal(row.p, scored.p_one_sided, row.id);
  }
});

test("the infraction counts match the released model's", () => {
  const infractions = score.arms.A0.infractions;
  assert.equal(data.layoutCollisions, infractions.collisions_layout);
  assert.equal(data.infractions, Object.values(infractions).reduce((sum, count) => sum + count, 0));
});
