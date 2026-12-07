import loop from "@/data/closed-loop.json";

const DOMAIN: [number, number] = [-8, 14];
const TICKS = [0, 10];
const RELEASED = loop.arms[0];
const releasedRate = (100 * RELEASED.failures) / RELEASED.rollouts;

const position = (value: number) => `${((value - DOMAIN[0]) / (DOMAIN[1] - DOMAIN[0])) * 100}%`;
const points = (value: number) => `${value < 0 ? "−" : "+"}${Math.abs(value).toFixed(1)}`;
const rate = ({ failures, rollouts }: { failures: number; rollouts: number }) => (100 * failures) / rollouts;

function FailureRates() {
  return (
    <div role="table" aria-label={`Share of ${RELEASED.rollouts} drives that failed, for each version of ${loop.model}`}>
      {loop.arms.map((arm) => (
        <div key={arm.id} role="row" className="grid grid-cols-[9.5rem_minmax(0,1fr)_3.5rem] items-center gap-4 border-b border-hairline py-3">
          <span role="rowheader" className={`t-title ${arm.id === "A2" ? "" : "font-normal text-ink-2"}`}>{arm.name}</span>
          <div role="cell" className="relative h-2 rounded-full bg-track">
            <div className={`absolute inset-y-0 left-0 rounded-full ${arm.id === "A2" ? "bg-ink" : "bg-ink-3"}`} style={{ width: `${rate(arm)}%` }} />
          </div>
          <span role="cell" className="t-data text-right text-sm font-medium text-ink">{rate(arm).toFixed(1)}%</span>
        </div>
      ))}
    </div>
  );
}

function Differences() {
  return (
    <div role="table" aria-label="Points fewer failures than the released model, with 95% intervals">
      {loop.comparisons.map((row) => {
        const [low, high] = row.ci95;
        return (
          <div key={row.id} role="row" className="grid grid-cols-[9.5rem_minmax(0,1fr)_3.5rem] items-center gap-4 border-b border-hairline py-3">
            <span role="rowheader" className={`t-title ${row.arm === "A2" ? "" : "font-normal text-ink-2"}`}>{row.name}</span>
            <div role="cell" className="relative h-4" title={`${row.name}: ${points(row.estimate)} points [${points(low)}, ${points(high)}], one-sided p ${row.p.toFixed(2)}`}>
              <div aria-hidden className="absolute -inset-y-1.5 w-px bg-ink-3" style={{ left: position(0) }} />
              <div className="absolute top-1/2 h-0.5 -translate-y-1/2 rounded-full bg-ink-3" style={{ left: position(low), width: `calc(${position(high)} - ${position(low)})` }} />
              <div className="absolute top-1/2 size-3 -translate-x-1/2 -translate-y-1/2 rounded-full bg-surface shadow-[inset_0_0_0_2px_var(--ink-3)]" style={{ left: position(row.estimate) }} />
            </div>
            <span role="cell" className="t-data text-right text-sm font-medium text-ink">{points(row.estimate)}</span>
          </div>
        );
      })}
      <div aria-hidden className="grid grid-cols-[9.5rem_minmax(0,1fr)_3.5rem] gap-4 pt-2">
        <span />
        <div className="relative h-4">
          {TICKS.map((tick) => (
            <span key={tick} className="t-label t-data absolute -translate-x-1/2" style={{ left: position(tick) }}>
              {tick === 0 ? "0" : points(tick).replace(".0", "")}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}

const primary = loop.comparisons[0];
const [primaryLow, primaryHigh] = primary.ci95;

const MEANING = [
  {
    term: "The main test did not pass",
    text: `The caption-targeted version failed ${rate(loop.arms[2]).toFixed(1)}% of drives against the released model's ${releasedRate.toFixed(1)}%. The difference, ${primary.estimate.toFixed(1)} points with a 95% interval of ${points(primaryLow)} to ${points(primaryHigh)}, has a one-sided p of ${primary.p.toFixed(2)}. The comparison with hazard-targeted data is run only if this one passes, so it was not.`,
  },
  {
    term: "Only a small effect fits the interval",
    text: `The interval stops at ${primaryHigh.toFixed(1)} points, about ${((100 * primaryHigh) / releasedRate).toFixed(0)}% of the released model's failures. A cut of a fifth of them, about ${(releasedRate / 5).toFixed(0)} points, lies outside it. That yardstick was picked after the result, not in the plan.`,
  },
  {
    term: "Most failures are crashes into the layout",
    text: `${loop.layoutCollisions} of the released model's ${loop.infractions} infractions are collisions with the layout. One possible reason, not checked: PlanT plans from a list of objects, and new data may be unable to teach it about an obstacle the list leaves out.`,
  },
  {
    term: "TransFuser++ is next",
    text: "The same test on TransFuser++, which drives from camera and lidar, is frozen and queued to drive. Its result is read once, like this one.",
  },
];

export function ClosedLoop() {
  return (
    <div>
      <p className="t-body mb-8 max-w-[46rem]">
        A second test asks whether the failure groups are useful. {loop.model}, a planner that drives from a list of nearby
        objects, was fine-tuned three ways, each with the same amount of data. One version mixes in scenarios written from
        the groups the caption method found. Each version drove the {loop.routes} Fail2Drive routes where those failures fell,
        under {loop.seeds} fresh traffic seeds. The routes were held out of training but not out of discovery. The plan
        was fixed before any retrained version drove.
      </p>
      <div className="grid gap-x-14 gap-y-10 lg:grid-cols-2">
        <div>
          <p className="t-title mb-1">Share of drives that failed</p>
          <FailureRates />
        </div>
        <div>
          <p className="t-title mb-1">Points fewer failures than the released model</p>
          <Differences />
          <p className="t-label mt-3">Hollow dots: every 95% interval crosses 0.</p>
        </div>
      </div>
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
