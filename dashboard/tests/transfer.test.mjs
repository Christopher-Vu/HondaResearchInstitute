import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const data = JSON.parse(readFileSync(new URL("../src/data/transfer.json", import.meta.url), "utf8"));
const report = readFileSync(new URL("../../results/h21/chance-floor/report.md", import.meta.url), "utf8");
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
