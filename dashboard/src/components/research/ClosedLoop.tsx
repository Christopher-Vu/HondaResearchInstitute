import loop from "@/data/closed-loop.json";

type Lane = (typeof loop.lanes)[number];
type Arm = Lane["arms"][number];

const DOMAIN: [number, number] = [-8, 20];
const TICKS = [0, 10, 20];
const [PLANT, TFPP] = loop.lanes;

const position = (value: number) => `${((value - DOMAIN[0]) / (DOMAIN[1] - DOMAIN[0])) * 100}%`;
const points = (value: number) => `${value < 0 ? "−" : "+"}${Math.abs(value).toFixed(1)}`;
const rate = ({ failures, rollouts }: Pick<Arm, "failures" | "rollouts">) => (100 * failures) / rollouts;
const armRate = (lane: Lane, id: string) => rate(lane.arms.find((arm) => arm.id === id)!);
const comparison = (lane: Lane, id: string) => lane.comparisons.find((row) => row.id === id)!;
const ROW = "grid grid-cols-[9.5rem_minmax(0,1fr)_3.5rem] items-center gap-4 border-b border-hairline py-3";

function FailureRates({ lane }: { lane: Lane }) {
  return (
    <div role="table" aria-label={`Share of ${lane.arms[0].rollouts} drives that failed, for each version of ${lane.model}`}>
      {lane.arms.map((arm) => (
        <div key={arm.id} role="row" className={ROW}>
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

function Differences({ lane }: { lane: Lane }) {
  return (
    <div role="table" aria-label={`${lane.model}: points fewer failures than the released model, with 95% intervals`}>
      {lane.comparisons.map((row) => {
        const [low, high] = row.ci95;
        const dot = low > 0 ? "bg-ink-3" : "bg-surface shadow-[inset_0_0_0_2px_var(--ink-3)]";
        return (
          <div key={row.id} role="row" className={ROW}>
            <span role="rowheader" className={`t-title ${row.arm === "A2" ? "" : "font-normal text-ink-2"}`}>{row.name}</span>
            <div role="cell" className="relative h-4" title={`${row.name}: ${points(row.estimate)} points [${points(low)}, ${points(high)}], one-sided p ${row.p.toFixed(3)}`}>
              <div aria-hidden className="absolute -inset-y-1.5 w-px bg-ink-3" style={{ left: position(0) }} />
              <div className="absolute top-1/2 h-0.5 -translate-y-1/2 rounded-full bg-ink-3" style={{ left: position(low), width: `calc(${position(high)} - ${position(low)})` }} />
              <div className={`absolute top-1/2 size-3 -translate-x-1/2 -translate-y-1/2 rounded-full ${dot}`} style={{ left: position(row.estimate) }} />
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

function LaneResult({ lane }: { lane: Lane }) {
  return (
    <div>
      <p className="t-title mb-4">
        {lane.model}, {lane.routes} routes × {lane.seeds} seeds
      </p>
      <div className="grid gap-x-14 gap-y-10 lg:grid-cols-2">
        <div>
          <p className="t-label mb-1">Share of drives that failed</p>
          <FailureRates lane={lane} />
        </div>
        <div>
          <p className="t-label mb-1">Points fewer failures than the released model</p>
          <Differences lane={lane} />
        </div>
      </div>
    </div>
  );
}

const plantH1 = comparison(PLANT, "H1");
const tfppH1 = comparison(TFPP, "H1");
const pointsLess = (id: string) => comparison(TFPP, id).estimate.toFixed(1);

const MEANING = [
  {
    term: "The main test did not pass on either model",
    text: `On ${PLANT.model} the caption-targeted version failed ${armRate(PLANT, "A2").toFixed(1)}% of drives against ${armRate(PLANT, "A0").toFixed(1)}%, ${points(plantH1.estimate)} points (one-sided p ${plantH1.p.toFixed(2)}). On ${TFPP.model} it failed ${armRate(TFPP, "A2").toFixed(1)}% against ${armRate(TFPP, "A0").toFixed(1)}%, ${points(tfppH1.estimate)} points [${points(tfppH1.ci95[0])}, ${points(tfppH1.ci95[1])}], p ${tfppH1.p.toFixed(3)}. The plan corrects for testing two models, so ${TFPP.model} had to reach ${TFPP.h1Level} and missed it.`,
  },
  {
    term: `On ${TFPP.model}, every fine-tuned version did better (descriptive)`,
    text: `Its generic and hazard-targeted versions failed ${armRate(TFPP, "A1").toFixed(1)}% and ${armRate(TFPP, "A3").toFixed(1)}% of drives, ${pointsLess("A1_vs_A0")} and ${pointsLess("A3_vs_A0")} points less than the released model, at the same planned frame budget. The caption-targeted one failed ${pointsLess("H1")} points less. No interval compares it with the generic one, so the caption groups are not shown to add anything over generic fine-tuning. The first two comparisons are descriptive and uncorrected.`,
  },
  {
    term: `${PLANT.model} mostly crashes into the layout`,
    text: `${PLANT.layoutCollisions} of its released model's ${PLANT.infractions} infractions are collisions with the layout. PlanT sees no camera image: it drives from a list of objects, a coarse road map and the route. One possible reason, not checked on these drives: its list takes its static objects, parked cars aside, from construction scenarios only, and new data may be unable to teach it about an obstacle the list leaves out.`,
  },
  {
    term: "Read once, as planned",
    text: `Each lane was scored once after its freeze, ${PLANT.model} on ${PLANT.scored} and ${TFPP.model} on ${TFPP.scored}. The secondary checks for ${TFPP.model} are scored too: on authored development routes the caption-targeted version failed +2.8 points [−4.2, +9.7] less often (descriptive; the interval includes 0), and on the Bench2Drive routes its driving score was +1.9 [−1.8, +5.3], within the planned margin, on a post hoc corrected rescore after the first read was invalid. On ${PLANT.model} the same check does not show that the driving score stays within the margin.`,
  },
];

export function ClosedLoop() {
  return (
    <div>
      <p className="t-body mb-8 max-w-[46rem]">
        A second test asks whether the failure groups are useful. Two planners, {PLANT.model} and {TFPP.model}, were each
        fine-tuned three ways with the same planned frame budget. One version mixes in scenarios written from the groups the
        caption method found in that model&apos;s failures. Each version drove the Fail2Drive routes where those failures
        fell, under fresh traffic seeds. The routes were held out of training but not out of discovery. The plan was fixed
        before any retrained version drove.
      </p>
      <div className="grid gap-y-12">
        {loop.lanes.map((lane) => (
          <LaneResult key={lane.lane} lane={lane} />
        ))}
      </div>
      <p className="t-label mt-3">Filled dot: the 95% interval lies above 0. Only the caption-targeted row is a test.</p>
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
