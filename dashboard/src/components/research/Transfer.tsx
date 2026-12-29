import transfer from "@/data/transfer.json";

type Row = (typeof transfer.rows)[number];

const WIDTH = 520;
const LEFT_X = 138;
const RIGHT_X = 338;
const TOP = 62;
const PLOT_HEIGHT = 270;
const MAX_RATIO = 3;
const LABEL_GAP = 15;

const ratio = (value: number) => `${value.toFixed(1)}×`;
const ratioRange = (values: number[]) => {
  const low = Math.min(...values);
  const high = Math.max(...values);
  return ratio(low) === ratio(high) ? ratio(low) : `${low.toFixed(1)}–${ratio(high)}`;
};
const signed = (value: number) => `${value < 0 ? "−" : "+"}${Math.abs(value).toFixed(3)}`;
const yOf = (value: number) => TOP + PLOT_HEIGHT * (1 - value / MAX_RATIO);

export function spreadLabels(targets: number[], minGap: number) {
  const order = targets.map((target, index) => ({ target, index })).sort((a, b) => a.target - b.target);
  const placed = new Array<number>(targets.length);
  let previous = -Infinity;
  for (const { target, index } of order) {
    previous = Math.max(target, previous + minGap);
    placed[index] = previous;
  }
  return placed;
}

const rowsOfKind = (...kinds: string[]) => transfer.rows.filter((row) => kinds.includes(row.kind));
const rowById = (id: string) => transfer.rows.find((row) => row.id === id) as Row;
const ratiosOf = (rows: Row[], model: "simlingoRatio" | "uniadRatio") => rows.map((row) => row[model]);

function Slopegraph() {
  const rightY = spreadLabels(transfer.rows.map((row) => yOf(row.uniadRatio)), LABEL_GAP);
  const leftY = spreadLabels(transfer.rows.map((row) => yOf(row.simlingoRatio)), LABEL_GAP);
  const height = TOP + PLOT_HEIGHT + 16;
  const description = transfer.rows
    .map((row) => `${row.id} ${ratio(row.simlingoRatio)} on SimLingo and ${ratio(row.uniadRatio)} on UniAD`)
    .join("; ");

  return (
    <svg viewBox={`0 0 ${WIDTH} ${height}`} className="h-auto w-full" role="img" aria-label={`Each method's score divided by the random-group floor: ${description}`}>
      <text x={LEFT_X} y={16} textAnchor="middle" className="fill-ink text-[13px] font-medium">SimLingo</text>
      <text x={LEFT_X} y={32} textAnchor="middle" className="fill-ink-3 text-[11px]">the search pool</text>
      <text x={RIGHT_X} y={16} textAnchor="middle" className="fill-ink text-[13px] font-medium">UniAD</text>
      <text x={RIGHT_X} y={32} textAnchor="middle" className="fill-ink-3 text-[11px]">blind</text>
      <line x1={LEFT_X} x2={RIGHT_X} y1={yOf(1)} y2={yOf(1)} stroke="var(--ink-3)" strokeWidth={1} strokeDasharray="4 4" />
      <text x={(LEFT_X + RIGHT_X) / 2} y={yOf(1) - 5} textAnchor="middle" className="fill-ink-3 text-[11px]">random groups</text>
      <line x1={LEFT_X} x2={LEFT_X} y1={yOf(MAX_RATIO)} y2={yOf(0)} stroke="var(--hairline)" />
      <line x1={RIGHT_X} x2={RIGHT_X} y1={yOf(MAX_RATIO)} y2={yOf(0)} stroke="var(--hairline)" />
      {[...transfer.rows]
        .map((row, index) => ({ row, index }))
        .sort((a, b) => Number(a.row.kind === "search") - Number(b.row.kind === "search"))
        .map(({ row, index }) => {
          const focal = row.kind === "search";
          const stroke = focal ? "var(--ink)" : "var(--ink-3)";
          const labelClass = focal ? "fill-ink text-[12px] font-medium" : "fill-ink-3 text-[12px]";
          return (
            <g key={row.id}>
              <line x1={LEFT_X} x2={RIGHT_X} y1={yOf(row.simlingoRatio)} y2={yOf(row.uniadRatio)} stroke={stroke} strokeWidth={focal ? 2 : 1} />
              <circle cx={LEFT_X} cy={yOf(row.simlingoRatio)} r={focal ? 3.5 : 2.5} fill={stroke} />
              <circle cx={RIGHT_X} cy={yOf(row.uniadRatio)} r={focal ? 3.5 : 2.5} fill={stroke} />
              <text x={LEFT_X - 10} y={leftY[index]} textAnchor="end" dominantBaseline="middle" className={labelClass}>{row.id} {ratio(row.simlingoRatio)}</text>
              <text x={RIGHT_X + 10} y={rightY[index]} dominantBaseline="middle" className={labelClass}>{row.id} {ratio(row.uniadRatio)}</text>
            </g>
          );
        })}
    </svg>
  );
}

const search = rowsOfKind("search");
const windowMeans = rowsOfKind("window-mean");
const caption = rowById("caption");
const behaviour = rowById("B3-behaviour");
const kept = (rows: Row[]) => {
  const shares = rows.map((row) => Math.round((100 * row.uniadRatio) / row.simlingoRatio));
  const [low, high] = [Math.min(...shares), Math.max(...shares)];
  return low === high ? `${low}%` : `${low}–${high}%`;
};

const second = transfer.secondFreshSeeds;
const [secondLow, secondHigh] = second.m23.interval;
const [secondLead, secondLeadLow, secondLeadHigh] = second.m23.minusBehaviour;

const captionFresh = transfer.captionFreshSeeds;
const captionTfpp = transfer.captionFreshTfpp;
const leadText = ([lead, low, high]: number[]) => `${signed(lead)} [${signed(low)}, ${signed(high)}]`;

const MEANING = [
  {
    term: "Captions and window means held",
    text: `Captions and the window means of ${windowMeans.map((row) => row.id).join(" and ")} kept ${kept([caption, ...windowMeans])} of their SimLingo level on UniAD.`,
  },
  {
    term: "The search finalists fell below chance",
    text: `${search.map((row) => row.id).join(" and ")} kept ${kept(search)} of theirs, ending below random groups. Behaviour, which was never searched, also fell (it kept ${kept([behaviour])}), so selection on one pool cannot be told apart from the change of model.`,
  },
  {
    term: "Behaviour is not shown to beat random groups on the blind model",
    text: `Behaviour scored ${ratio(behaviour.uniadRatio)} the random floor on UniAD, so beating it there is a low bar. It shows no clear link to the failure types on the fresh TransFuser++ drives either. It does beat random groups on SimLingo, where captions lead it on the test pool but not clearly on fresh seeds.`,
  },
  {
    term: "Fresh seeds, same model",
    text: `On ${transfer.freshSeeds.routes} SimLingo drives no one had seen, m23 scored ${ratio(transfer.freshSeeds.ratios.m23)} the random floor and the infraction log ${ratio(transfer.freshSeeds.ratios.B3_infraction)}. The test fixed in advance reads no conclusion, and that reading moves between fell and held with the scoring window and the number of groups scored. Adding a third fresh seed, read descriptively, puts m23 at 2.8×.`,
  },
  {
    term: "Two more fresh seeds read high and much of that is one failure type",
    text: `On ${second.routes} further SimLingo drives, under a rule locked before they ran, m23 scored ${ratio(second.m23.ratio)} the random floor (95% interval ${ratio(secondLow)} to ${ratio(secondHigh)}), which the rule reads as high. Much of that rests on ${second.withoutCarrier.failingRoutes} failures with pedestrians on the road: without that type m23 scores ${ratio(second.withoutCarrier.ratio)}, a check added afterwards. Its lead over behaviour there is not shown (${signed(secondLead)} [${signed(secondLeadLow)}, ${signed(secondLeadHigh)}]). This says nothing about other models, or about whether the search inflated m23.`,
  },
  {
    term: "Captions on fresh SimLingo drives: the lead is not shown again",
    text: `On ${captionFresh.routes} SimLingo drives from five fresh seeds, under a plan locked before any frame was described, captions lead behaviour by ${leadText(captionFresh.minusBehaviour)}. A second set of descriptions, added afterwards, gives ${leadText(captionFresh.secondRound)}. Both ranges include zero, which does not show that captions are no better.`,
  },
  {
    term: "Captions on fresh TransFuser++ drives: random dealing rarely gives a lead this large",
    text: `On ${captionTfpp.routes.toLocaleString("en-US")} TransFuser++ drives of the same routes from six fresh seeds, under a plan locked before any of them ran, captions lead behaviour by ${leadText(captionTfpp.minusBehaviour)}, and by ${leadText(captionTfpp.secondRound)} with a second set of descriptions. A lead above zero says little here: when the failing route pairs are dealt at random among the failure types, the same rule finds one in ${captionTfpp.randomTypes.replicates} of ${captionTfpp.randomTypes.tries} tries. A lead of this size is rarer: ${captionTfpp.matchedRandomTypes.reachTheLead} of ${captionTfpp.matchedRandomTypes.tries.toLocaleString("en-US")} tries reach it when each type also keeps its number of failing drives. Both checks were added afterwards, and the second was preferred only after the first had proved too generous on SimLingo drives. Neither has run on the three test pools. Captions are not shown to beat the infraction log (${leadText(captionTfpp.minusInfraction)}). Four of behaviour's ten groups add almost nothing; without those, a check added afterwards, the lead is no longer clear of zero.`,
  },
  {
    term: "Not checked on TransFuser++",
    text: "TransFuser++, the finalists' first held-out model, has no random floor to check this pattern on. The comparison with behaviour does not support it, because query-mean ranks below behaviour there.",
  },
];

export function Transfer() {
  return (
    <div>
      <p className="t-body mb-8 max-w-[46rem]">
        Each method&apos;s score divided by what random groups of failing routes reach. Added after the results.
      </p>
      <div className="max-w-[40rem]">
        <Slopegraph />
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
