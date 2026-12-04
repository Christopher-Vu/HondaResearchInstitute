import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const read = (path) => readFileSync(new URL(path, import.meta.url), "utf8");
const data = JSON.parse(read("../src/data/method-search.json"));
const log = read("../../docs/research/experiments/f2d-dev-simlingo/VARIANTS.md");
const section = log.slice(log.indexOf("### Exploratory, H21b pool, laptop j28-j39"));

const plain = (value) => value.toFixed(3);
const signed = (value) => `${value < 0 ? "−" : "+"}${Math.abs(value).toFixed(3)}`;
const scored = ({ score, gaps }) => `${plain(score)} (${gaps.map(plain).join(" / ")})`;

test("every new method's scores are printed on its row of the try log", () => {
  for (const row of data.rows) {
    const line = section.split("\n").find((candidate) => candidate.startsWith(`| ${row.id} |`));
    assert.ok(line, `${row.id} has no row`);
    assert.ok(line.includes(scored(row)), `${row.id}: ${scored(row)}`);
    const [lead, low, high] = row.minusM23;
    assert.ok(line.includes(`${signed(lead)} [${signed(low)}, ${signed(high)}]`), `${row.id} minus m23`);
  }
});

test("the reference rows match the rivals recorded on the same pool", () => {
  for (const reference of data.references) {
    const line = log.split("\n").find((candidate) => candidate.startsWith(`| ${reference.id} | 2026-11-19 | H21 x3 |`));
    assert.ok(line?.includes(scored(reference)), reference.id);
  }
  assert.ok(section.includes(`(232 + 10 = ${data.pool.triesAfter} methods tried)`));
});
