"use client";

import { useState } from "react";
import { columnRows, FINAL, formatInterval, methodName, toInterval, VERDICT_TEXT, verdictOf } from "@/lib/research";
import { IntervalChart, VerdictLegend } from "./IntervalChart";

const { columns, rows, behaviourScore } = FINAL.finalTable;
const MODELS = ["UniAD", "Pooled"] as const;
const MODEL_NOTE: Record<(typeof MODELS)[number], string> = {
  UniAD: "blind, no method tuned on it",
  Pooled: "all three models; two were used in development",
};

const toggle =
  "rounded-full px-3 py-1.5 text-sm font-medium transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";
const toggleState = (on: boolean) => (on ? "bg-ink text-page" : "text-ink-2 hover:bg-track hover:text-ink");

function ColumnPicker({ column, onPick }: { column: number; onPick: (index: number) => void }) {
  return (
    <div role="radiogroup" aria-label="Column of the final table" className="flex flex-wrap gap-x-6 gap-y-3">
      {MODELS.map((model) => (
        <div key={model} className="flex flex-wrap items-center gap-1">
          <span className="t-title mr-1.5 text-ink">{model}</span>
          {columns.map((candidate, index) => candidate.model !== model ? null : (
            <button
              key={candidate.key} type="button" role="radio" aria-checked={index === column}
              aria-label={`${model}, ${candidate.units}`}
              onClick={() => onPick(index)}
              className={`${toggle} ${toggleState(index === column)}`}
            >
              {candidate.units.replace(" units", "").replace(" gaps", "")}
            </button>
          ))}
        </div>
      ))}
    </div>
  );
}

function Detail({ id, column }: { id: string; column: number }) {
  const row = rows.find((candidate) => candidate.id === id) ?? rows[0];
  const interval = toInterval(row.cells[column]);
  return (
    <div aria-live="polite" className="rounded-lg bg-track/60 px-4 py-3">
      <p className="t-title">
        {methodName(row.id)} <span className="t-code ml-1">{row.id}</span>
      </p>
      <p className="t-body mt-1">
        <span className="t-data font-semibold text-ink">{formatInterval(interval)}</span> against behaviour monitoring&apos;s
        score of <span className="t-data">{behaviourScore[column].toFixed(3)}</span>: {VERDICT_TEXT[verdictOf(interval)]}.
      </p>
    </div>
  );
}

function Cell({ values, selected }: { values: number[]; selected: boolean }) {
  const interval = toInterval(values);
  const verdict = verdictOf(interval);
  const weight = verdict === "tie" ? "text-ink-3" : "font-semibold text-ink";
  return (
    <td className={`t-data whitespace-nowrap px-3 py-2 text-right ${selected ? "bg-track/70" : ""} ${weight}`}>
      {formatInterval(interval)}
    </td>
  );
}

function ResultsTable({ column }: { column: number }) {
  return (
    <div className="space-y-3">
      <p className="t-label">
        Each cell is the row&apos;s lead over behaviour monitoring with its 95% interval. Bold cells have the whole interval on one side of zero.
      </p>
      <div className="overflow-x-auto">
      <table className="w-full min-w-[64rem] text-sm">
        <caption className="sr-only">Final table: lead over behaviour monitoring by method and column</caption>
        <thead>
          <tr className="border-b border-hairline text-left">
            <th scope="col" className="t-label sticky left-0 bg-page py-2 pr-3 font-medium">Method</th>
            {columns.map((candidate, index) => (
              <th key={candidate.key} scope="col" className={`t-label px-3 py-2 text-right font-medium ${index === column ? "bg-track/70 text-ink" : ""}`}>
                {candidate.model}, {candidate.units.toLowerCase()}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id} className="border-b border-hairline">
              <th scope="row" className="sticky left-0 min-w-[11rem] bg-page py-2 pr-3 text-left font-normal text-ink-2">
                {methodName(row.id)}
                <span className="t-code block">{row.id}</span>
              </th>
              {row.cells.map((values, index) => <Cell key={columns[index].key} values={values} selected={index === column} />)}
            </tr>
          ))}
          <tr>
            <th scope="row" className="sticky left-0 min-w-[11rem] bg-page py-2 pr-3 text-left font-normal text-ink-2">
              Behaviour monitoring&apos;s own score
              <span className="t-code block">B3-behaviour</span>
            </th>
            {behaviourScore.map((score, index) => (
              <td key={columns[index].key} className={`t-data px-3 py-2 text-right text-ink-2 ${index === column ? "bg-track/70" : ""}`}>{score.toFixed(3)}</td>
            ))}
          </tr>
        </tbody>
      </table>
      </div>
    </div>
  );
}

export function ResultsExplorer() {
  const [column, setColumn] = useState(0);
  const [view, setView] = useState<"chart" | "table">("chart");
  const [activeId, setActiveId] = useState(rows[0].id);
  const current = columns[column];
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <ColumnPicker column={column} onPick={setColumn} />
        <div role="radiogroup" aria-label="Show as" className="flex gap-1 rounded-full bg-track p-1">
          {(["chart", "table"] as const).map((option) => (
            <button
              key={option} type="button" role="radio" aria-checked={view === option} onClick={() => setView(option)}
              className={`${toggle} ${view === option ? "bg-surface text-ink shadow-sm" : "text-ink-2 hover:text-ink"}`}
            >
              {option === "chart" ? "Chart" : "Table"}
            </button>
          ))}
        </div>
      </div>
      <p className="t-label">
        {current.model} ({MODEL_NOTE[current.model as (typeof MODELS)[number]]}), {current.units.toLowerCase()}.
      </p>
      {view === "chart" ? (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-[minmax(0,1fr)_20rem] lg:items-start">
          <div className="space-y-3">
            <VerdictLegend />
            <IntervalChart
              rows={columnRows(rows, column)} activeId={activeId} onActivate={setActiveId}
              label={`Lead over behaviour monitoring, ${current.model}, ${current.units.toLowerCase()}`}
            />
          </div>
          <Detail id={activeId} column={column} />
        </div>
      ) : (
        <ResultsTable column={column} />
      )}
    </div>
  );
}
