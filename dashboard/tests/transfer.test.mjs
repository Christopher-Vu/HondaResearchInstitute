import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const data = JSON.parse(readFileSync(new URL("../src/data/transfer.json", import.meta.url), "utf8"));
const report = readFileSync(new URL("../../results/h21/chance-floor/report.md", import.meta.url), "utf8");
const readJson = (path) => JSON.parse(readFileSync(new URL(`../../${path}`, import.meta.url), "utf8"));
const lines = report.split("\n");
const cells = (line) => line.split("|").slice(1, -1).map((cell) => cell.trim().replaceAll("`", ""));

const sectionLines = (start, end) => {
  const from = lines.findIndex((line) => line.startsWith(start));
  const to = lines.findIndex((line, index) => index > from && line.startsWith(end));
  return lines.slice(from, to).filter((line) => line.startsWith("|")).map(cells);
};

test("each ratio is the score over its floor, within the rounding of the printed score and floor", () => {
  for (const row of data.rows) {
    for (const model of ["simlingo", "uniad"]) {
      const floor = data.floors[model];
      const slack = (0.0005 + row[`${model}Ratio`] * 0.00005) / floor;
      assert.ok(Math.abs(row[`${model}Ratio`] - row[model] / floor) <= slack, `${row.id} ${model}`);
    }
  }
});

test("the kinds are as described", () => {
  const kinds = Object.fromEntries(data.rows.map((row) => [row.id, row.kind]));
  assert.deepEqual(kinds, {
    caption: "caption",
    "query-mean": "window-mean",
    "img-mean": "window-mean",
    m23: "search",
    m40: "search",
    "B3-infraction": "baseline",
    "B7-pool": "baseline",
    "B3-behaviour": "baseline",
  });
});

test("SimLingo scores match section A of the chance-floor report", () => {
  const table = new Map(sectionLines("## A.", "## B.").map(([name, score]) => [name.replace(/ \(.*\)$/, ""), score]));
  for (const row of data.rows) assert.equal(table.get(row.id), row.simlingo.toFixed(3), row.id);
});

test("UniAD scores match the section C table", () => {
  const table = new Map(sectionLines("## C.", "### Per-unit").filter((cell) => cell.length > 4).map((cell) => [cell[1], cell[3]]));
  for (const row of data.rows) assert.equal(table.get(row.id), row.uniad.toFixed(3), row.id);
});

test("the second fresh-seed read matches the H27b result files", () => {
  const second = data.secondFreshSeeds;
  const stored = readJson(second.source);
  const pool = stored.pools["s30-31"].primary;
  const lead = stored.pools["s30-31"].job_read.m23.minus_B3_behaviour;
  assert.equal(second.result, stored.result);
  assert.equal(second.routes, pool.routes);
  assert.equal(second.m23.ratio.toFixed(2), stored.m23_ratio.toFixed(2));
  assert.deepEqual(second.m23.interval.map((end) => end.toFixed(2)), pool.ratios.m23.interval.map((end) => end.toFixed(2)));
  assert.deepEqual(second.m23.minusBehaviour.map((value) => value.toFixed(3)), [lead.delta, ...lead.interval].map((value) => value.toFixed(3)));
});

test("m23 without its carrying unit matches the independent recount", () => {
  const { unit, failingRoutes, ratio } = data.secondFreshSeeds.withoutCarrier;
  const { counts, rows } = readJson("results/h21/h27b-check-20261224/results.json").points["30+31"];
  assert.equal(counts[`F2D_${unit}`][0], failingRoutes);
  assert.equal(rows.m23.ratio_without_unit[`F2D_${unit}`].toFixed(2), ratio.toFixed(2));
});

test("the caption read on fresh seeds matches the H28 result files", () => {
  const fresh = data.captionFreshSeeds;
  const stored = readJson(fresh.source);
  const three = ({ delta, interval }) => [delta, ...interval].map((value) => value.toFixed(3));
  assert.equal(fresh.result, stored.result);
  assert.equal(fresh.routes, stored.routes);
  assert.deepEqual(fresh.minusBehaviour.map((value) => value.toFixed(3)), three(stored.rows.caption.minus_B3_behaviour));
  assert.deepEqual(fresh.secondRound.map((value) => value.toFixed(3)), three(readJson(fresh.secondRoundSource).rows.caption.minus_B3_behaviour));
});

test("the caption read on fresh TransFuser++ seeds matches the H29 result file", () => {
  const fresh = data.captionFreshTfpp;
  const stored = readJson(fresh.source);
  const three = ({ delta, interval }) => [delta, ...interval].map((value) => value.toFixed(3));
  assert.equal(fresh.result, stored.result);
  assert.equal(fresh.routes, stored.coverage.scored);
  assert.deepEqual(fresh.minusBehaviour.map((value) => value.toFixed(3)), three(stored.primary));
  assert.deepEqual(fresh.secondRound.map((value) => value.toFixed(3)), three(stored.secondary["second set of descriptions"]));
  assert.deepEqual(fresh.minusInfraction.map((value) => value.toFixed(3)), three(stored.secondary["minus B3-infraction"]));
});

test("the random failure types on the fresh TransFuser++ drives match the check's output", () => {
  const { source, tries, replicates } = data.captionFreshTfpp.randomTypes;
  const line = readFileSync(new URL(`../../${source}`, import.meta.url), "utf8").split("dealt again into units of the real sizes")[1];
  const [, word, total] = line.match(/`replicates` (\d+), .*? of (\d+);/);
  assert.deepEqual([replicates, tries], [word, total].map(Number));
});

test("the stricter random failure types match the share in the matched deal's output", () => {
  const { source, tries, reachTheLead } = data.captionFreshTfpp.matchedRandomTypes;
  const output = readFileSync(new URL(`../../${source}`, import.meta.url), "utf8");
  const locked = output.split("minus B3_behaviour, rank_averaged")[1];
  const cells = locked.split("\n").find((line) => line.startsWith("| this pool | caption |")).split("|").map((cell) => cell.trim());
  const [, share] = cells[11].split(", ");
  assert.equal(Number(output.match(/(\d+) deals\./)[1]), tries);
  assert.equal(cells[3], `+${data.captionFreshTfpp.minusBehaviour[0].toFixed(3)}`);
  assert.equal(((reachTheLead + 1) / (tries + 1)).toFixed(4), share);
});
