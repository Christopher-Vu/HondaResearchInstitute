import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const read = (path) => readFileSync(new URL(path, import.meta.url), "utf8");
const data = JSON.parse(read("../src/data/final-read.json"));
const table = read("../../docs/research/comparison-table.md");
const chance = JSON.parse(read("../../results/h21/chance-floor/chance.json")).uniad.multiplicity;

const isNegative = (value) => value < 0 || Object.is(value, -0);
const lead = (value) => `${isNegative(value) ? "−" : "+"}${Math.abs(value).toFixed(3)}`;
const bound = (value) => `${isNegative(value) ? "−" : ""}${Math.abs(value).toFixed(3)}`;
const cell = ([value, low, high]) => `${lead(value)} [${bound(low)}, ${bound(high)}]`;

const finalSection = table.slice(table.indexOf("## Final UniAD read"), table.indexOf("The interim tables below"));
const tableLine = (section, id) => section.split("\n").find((line) => line.startsWith(`| **${id}**`) || line.startsWith(`| ${id} `) || line.startsWith(`| \`${id}\``));

test("every UniAD-primary number is printed in the final table", () => {
  for (const row of data.finalTable.rows) {
    const line = tableLine(finalSection, row.id);
    assert.ok(line, `${row.id} has no line in the final table`);
    assert.ok(line.includes(cell(row.cells[0])), `${row.id}: ${cell(row.cells[0])} not in ${line}`);
  }
  assert.ok(tableLine(finalSection, "B3-behaviour (score)").includes(`| ${data.finalTable.behaviourScore[0].toFixed(3)} |`));
});

test("every final-table cell sits in its own column", () => {
  for (const row of data.finalTable.rows) {
    const columns = tableLine(finalSection, row.id).split("|").slice(2, 8).map((text) => text.replaceAll("*", "").trim());
    assert.deepEqual(columns, row.cells.map(cell), row.id);
  }
});

test("development-model numbers match the per-model primary table", () => {
  const primary = table.slice(table.indexOf("## Primary units"), table.indexOf("## Other unit sets"));
  for (const row of data.devModels.rows) {
    const columns = tableLine(primary, row.id).split("|").slice(2, 4);
    row.cells.forEach((values, index) => assert.ok(columns[index].includes(cell(values)), `${row.id} ${data.devModels.columns[index].model}`));
  }
});

test("chance shares are the conservative null-2 shares in chance.json", () => {
  assert.equal(data.chance.bar, chance.bonferroni_bar);
  for (const row of data.chance.rows) {
    const source = chance.cells.find((candidate) => candidate.row === row.id && candidate.unit === "two-unit mean");
    assert.equal(row.share, source.null2_max_share_rounding_low, row.id);
    assert.deepEqual(row.ci, source.null2_share_ci95, row.id);
    assert.equal(row.score, source.score, row.id);
  }
  const pedestrians = chance.cells.find((candidate) => candidate.row === "caption" && candidate.unit === "F2D_PedestriansOnRoad");
  assert.equal(data.chance.captionPedestrians.score, pedestrians.score);
  assert.equal(data.chance.captionPedestrians.rounding, pedestrians.rounding);
  assert.equal(data.chance.captionPedestrians.shareAtScore, pedestrians.null2_max_share);
  assert.equal(data.chance.captionPedestrians.share, pedestrians.null2_max_share_rounding_low);
});
