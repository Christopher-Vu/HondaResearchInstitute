import { Legend, MARK } from "@/components/Legend";
import search from "@/data/method-search.json";

type Scored = { id: string; name: string; score: number; gaps: number[] };

const SCALE_MAX = 0.55;
const COLUMNS = ["Overall", ...search.gaps];
const FINALIST = search.references[0];
const FINALIST_VALUES = [FINALIST.score, ...FINALIST.gaps];
const FAMILIES = [
  { id: "scene", title: "Reading scene content" },
  { id: "stability", title: "Stable groups and pass/fail supervision" },
];
const GRID = "grid grid-cols-2 gap-x-6 gap-y-2 md:grid-cols-[minmax(0,19rem)_repeat(4,minmax(0,1fr))] md:gap-x-10 md:items-center";

const percent = (value: number) => `${(Math.min(value, SCALE_MAX) / SCALE_MAX) * 100}%`;

function barTone(row: Scored, value: number, column: number): string {
  if (row.id === FINALIST.id) return "bg-ink";
  if (search.references.some((reference) => reference.id === row.id)) return "bg-ink-3";
  return value > FINALIST_VALUES[column] ? "bg-accent" : "bg-ink-3/55";
}

function Cell({ row, value, column }: { row: Scored; value: number; column: number }) {
  return (
    <div title={`${row.name}, ${COLUMNS[column].toLowerCase()}: ${value.toFixed(3)} (finalist ${FINALIST_VALUES[column].toFixed(3)})`}>
      <span className="t-label md:hidden">{COLUMNS[column]}</span>
      <div className="flex items-center gap-2.5">
        <div className="relative h-2 min-w-0 flex-1 rounded-full bg-track">
          <div className={`absolute inset-y-0 left-0 rounded-full ${barTone(row, value, column)}`} style={{ width: percent(value) }} />
          <div aria-hidden className="absolute -inset-y-1 w-0.5 rounded-full bg-ink" style={{ left: percent(FINALIST_VALUES[column]) }} />
        </div>
        <span className="t-data w-10 shrink-0 text-right text-sm font-medium text-ink">{value.toFixed(3)}</span>
      </div>
    </div>
  );
}

function Row({ row }: { row: Scored }) {
  const values = [row.score, ...row.gaps];
  return (
    <div className={`${GRID} border-b border-hairline py-3`}>
      <p className="t-title col-span-2 md:col-span-1">
        {row.name}
        <span className="t-code ml-2 font-normal">{row.id}</span>
      </p>
      {values.map((value, column) => <Cell key={COLUMNS[column]} row={row} value={value} column={column} />)}
    </div>
  );
}

function Matrix() {
  return (
    <div role="table" aria-label="Development-pool scores of the ten new methods and three reference methods, overall and per failure type">
      <div className={`${GRID} t-label hidden pb-2 md:grid`} aria-hidden>
        {["", ...COLUMNS].map((title) => <span key={title}>{title}</span>)}
      </div>
      {search.references.map((row) => <Row key={row.id} row={row} />)}
      {FAMILIES.map((family) => (
        <div key={family.id} className="mt-5">
          <p className="t-title pb-1 text-ink-2">{family.title}</p>
          {search.rows.filter((row) => row.family === family.id).map((row) => <Row key={row.id} row={row} />)}
        </div>
      ))}
    </div>
  );
}

const MEANING = [
  {
    term: "Changing the recipe did not help",
    text: "Ten different ways of reading the same activations score between 0.149 and 0.327 overall, all below the finalist's 0.395 (top-10 best match, a secondary score). These are development-pool scores, so they do not say what the activation methods lacked on the blind model.",
  },
  {
    term: "Pedestrians stay out of reach",
    text: "None of these ten scores above 0.167 on the pedestrian failures. The finalist scores 0.444 there, but this is the pool it was picked on, and on the blind model it scored no better than random groups. Of the 52 later tries tallied, six reach 0.444 or more there, and all six rely on the finalist's own 4-route group: five hold it exactly and one holds it inside a 5-route group.",
  },
  {
    term: "One lead worth checking",
    text: "The method that checks each group with a second view finds the custom-obstacle failures at 0.387, close to the infraction log's 0.394 and well above the finalist's 0.210. It was not checked under resampling.",
  },
  {
    term: "Why none of this counts yet",
    text: `This pool had been read by ${search.pool.triesAfter} methods after this batch and by at least 325 when the search was stopped on 2026-12-14, so a winner here would only be a candidate. A claim needs a method frozen in advance and scored on a fresh blind pool, and there is none yet.`,
  },
];

export function MethodSearch() {
  return (
    <div>
      <p className="t-body mb-5 max-w-[46rem]">
        After the blind read, ten new activation methods were tried on the development pool ({search.pool.routes} routes,{" "}
        {search.pool.failing} failing). Each recipe was written down before it was scored. None beat the activation
        finalist overall.
      </p>
      <div className="mb-4">
        <Legend
          items={[
            { label: "Above the finalist", className: MARK.accent },
            { label: "Finalist's score", className: "w-0.5! rounded-full bg-ink" },
          ]}
        />
      </div>
      <Matrix />
      <dl className="mt-10 grid gap-x-14 gap-y-6 md:grid-cols-2">
        {MEANING.map((item) => (
          <div key={item.term}>
            <dt className="t-title">{item.term}</dt>
            <dd className="t-body mt-1">{item.text}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
