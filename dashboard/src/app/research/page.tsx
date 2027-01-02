import { ArrowLeft, GithubLogo, Hourglass } from "@phosphor-icons/react/dist/ssr";
import type { Metadata } from "next";
import Link from "next/link";
import { AgainstLuckClip } from "@/components/research/AgainstLuckClip";
import { BlindModelClip } from "@/components/research/BlindModelClip";
import { ClosedLoop } from "@/components/research/ClosedLoop";
import { MethodSearch } from "@/components/research/MethodSearch";
import { ResultsExplorer } from "@/components/research/ResultsExplorer";
import { ThreeModelsClip } from "@/components/research/ThreeModelsClip";
import { Transfer } from "@/components/research/Transfer";
import { Section } from "@/components/Section";
import loop from "@/data/closed-loop.json";
import search from "@/data/method-search.json";
import transfer from "@/data/transfer.json";
import { FINAL } from "@/lib/research";
import { REPO_URL } from "@/lib/source";

export const metadata: Metadata = {
  title: "Final blind read",
  description: "Seven ways to find a driving model's failure modes, compared with behaviour monitoring on a model none was tuned on.",
};

const TIMELINE = [
  { date: "2026-11-19", event: "Plan tagged as views-prereg-v1, before any UniAD test-pool outcome was read." },
  { date: "2026-11-22", event: "Interim read on the UniAD routes driven by then." },
  { date: "2026-11-25", event: "Final blind read on the full UniAD pool, the result of record." },
  { date: "2026-11-28", event: "Two independent checks of the final table." },
  { date: "2026-11-29", event: "Chance check against random groups, added after the results." },
  { date: "2026-11-30", event: "Chance check rerun with 100,000 draws and one bar over 16 comparisons." },
  { date: "2026-12-01", event: "Ten new activation methods tried on the development pool; none beat the finalist." },
  { date: "2026-12-04", event: "Retraining plan tagged as closed-loop-prereg-v1, before any retrained model drove." },
  { date: "2026-12-06", event: "PlanT 2.0 retraining test read once: targeted retraining did not measurably change its failures." },
  { date: "2026-12-07", event: "Scores divided by the random-group floor: the search finalists fell below it on the blind model, and behaviour fell to it." },
  { date: "2026-12-08", event: "Fresh SimLingo seeds read once: the test fixed in advance reads no conclusion." },
  { date: "2026-12-09", event: "TransFuser++ retraining test read once: the caption-targeted version missed the corrected level." },
  { date: "2026-12-14", event: "Method search on the development pool stopped after at least 325 tries; the finalist stays frozen." },
  { date: "2026-12-23", event: "Two more fresh SimLingo seeds read once under a new locked rule: m23 reads high. A check added afterwards finds that much of that is one failure type." },
  { date: "2026-12-24", event: "Captions scored once on 963 fresh SimLingo drives under a locked rule: the lead over behaviour is not shown (+0.021 [−0.027, 0.062])." },
  { date: "2026-12-28", event: "Captions scored once on 1,194 fresh TransFuser++ drives of the same routes under a locked rule: a lead over behaviour of +0.093 [0.035, 0.146]. In checks added afterwards, dealing the failures at random among the failure types also gave a lead in 160 of 200 tries, and a stricter deal gave one this large in 4 of 10,000." },
];

const OPEN = [
  "The independent rescore waits for each method's groups from the cluster.",
  "The matching chance tests, random groups of each method's own sizes, are owed until those groups arrive.",
  "A new method counts only on a fresh blind pool, since this one has now been read.",
  "The TransFuser++ retraining test was read once; whether targeting adds anything over generic fine-tuning needs an interval the plan does not compute.",
];

const uniadScore = (id: string) => transfer.rows.find((row) => row.id === id)!.uniad.toFixed(3);
const TFPP = loop.lanes[1];
const pointsLess = (id: string) => TFPP.comparisons.find((row) => row.id === id)!.estimate.toFixed(1);
const { randomTypes } = transfer.captionFreshTfpp;

function MethodList() {
  return (
    <dl className="divide-y divide-hairline">
      {FINAL.methods.rows.map((method) => (
        <div key={method.id} className="grid gap-x-8 gap-y-1 py-3.5 md:grid-cols-[14rem_minmax(0,1fr)_minmax(0,1fr)]">
          <dt className="t-title">
            {method.name}
            <span className="t-code mt-0.5 block font-normal">{method.id}</span>
          </dt>
          <dd className="t-body">{method.reads}</dd>
          <dd className="t-body">{method.groups}</dd>
        </div>
      ))}
    </dl>
  );
}

function Timeline() {
  return (
    <ol className="relative ml-1.5 border-l border-hairline">
      {TIMELINE.map((item, index) => (
        <li key={item.date} className="relative pb-5 pl-5 last:pb-0">
          <span aria-hidden className={`absolute -left-[5px] top-1.5 size-[9px] rounded-full ${index === 2 ? "bg-accent" : "bg-ink-3"} shadow-[0_0_0_3px_var(--page)]`} />
          <time dateTime={item.date} className="t-label t-data block">{item.date}</time>
          <p className="t-body text-ink">{item.event}</p>
        </li>
      ))}
    </ol>
  );
}

function StillOpen() {
  return (
    <ul className="space-y-3">
      {OPEN.map((item) => (
        <li key={item} className="flex gap-3">
          <Hourglass size={18} aria-hidden className="mt-0.5 shrink-0 text-ink-3" />
          <p className="t-body">{item}</p>
        </li>
      ))}
    </ul>
  );
}

export default function ResearchPage() {
  return (
    <div className="mx-auto max-w-[1320px] px-4 pb-16 sm:px-8">
      <header className="flex h-16 items-center justify-between gap-4 border-b border-hairline">
        <Link href="/" className="flex items-center gap-2 text-sm font-medium text-ink-2 transition-colors duration-150 hover:text-ink">
          <ArrowLeft size={16} aria-hidden />
          Status dashboard
        </Link>
        <a href={REPO_URL} className="flex items-center gap-2 text-sm font-medium text-ink-2 transition-colors duration-150 hover:text-ink">
          <GithubLogo size={20} aria-hidden />
          Repository
        </a>
      </header>

      <div className="max-w-[60rem] py-10 lg:py-14">
        <h1 className="t-headline">Captions rank above behaviour on the blind model but the best method is not settled</h1>
        <p className="t-body mt-4 max-w-[46rem]">
          UniAD is the one driving model no method was tuned on. There the rule fixed in advance ranks the caption method (camera
          frames, described in words, then grouped) above behaviour monitoring, and by a small margin the infraction log too. No
          activation method is shown to rank above behaviour, though a plain average of UniAD&apos;s own queries scores as high as the
          captions ({uniadScore("query-mean")} against {uniadScore("caption")}). By checks added afterwards, behaviour scores no better there than random groups
          ({uniadScore("B3-behaviour")} against {transfer.floors.uniad.toFixed(3)}), no method is clearly better than luck, and only SimLingo&apos;s test pool shows a caption
          lead over a rival that beats random groups. On fresh drives of the same routes, captions lead on TransFuser++ but not
          clearly on SimLingo. In another check added afterwards, failures dealt at random among the failure types also give a
          TransFuser++ lead in {randomTypes.replicates} of {randomTypes.tries} tries, though rarely one that large. Also added afterwards: with no signal in either list, the same rule puts captions ahead in 96 of 200 tries on those TransFuser++ drives and in 17 to 32 on three overlapping sets of those SimLingo drives, where a fair rule would in about 5. It was not checked on the test pools, so no lead here is a win yet. In a separate test, retraining on scenarios written
          from the caption groups passed on neither PlanT 2.0 nor TransFuser++. TransFuser++ failed {pointsLess("H1")} points less, which missed the corrected level, and {pointsLess("A1_vs_A0")} points less after
          generic fine-tuning, and no interval compares the two.
        </p>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <BlindModelClip />
        <ThreeModelsClip />
        <AgainstLuckClip />
      </div>

      <Section id="final-table" title="Final table" className="mt-14" aside={<span className="t-label">UniAD job 41710304</span>}>
        <ResultsExplorer />
      </Section>

      <Section id="transfer" title="What held on the blind model" className="mt-14" aside={<span className="t-label">Post hoc</span>}>
        <Transfer />
      </Section>

      <Section id="closed-loop" title="Retraining on the found failures" className="mt-14" aside={<span className="t-label">{loop.lanes.map((lane) => lane.model).join(" and ")}, pre-registered</span>}>
        <ClosedLoop />
      </Section>

      <Section id="method-search" title="Ten new activation methods" className="mt-14" aside={<span className="t-label">Development pool, {search.date}</span>}>
        <MethodSearch />
      </Section>

      <Section id="methods" title="What each method reads" className="mt-14">
        <div className="t-label hidden grid-cols-[14rem_minmax(0,1fr)_minmax(0,1fr)] gap-x-8 pb-2 md:grid" aria-hidden>
          <span />
          <span>Reads</span>
          <span>How it groups failing routes</span>
        </div>
        <MethodList />
      </Section>

      <div className="mt-14 grid gap-14 md:grid-cols-2">
        <Section id="timeline" title="Timeline">
          <Timeline />
        </Section>
        <Section id="open" title="Still open">
          <StillOpen />
        </Section>
      </div>

      <footer className="t-label mt-16 space-y-1 border-t border-hairline pt-5">
        <p>Leads and intervals: {FINAL.finalTable.source}; SimLingo and TransFuser++: {FINAL.devModels.source}.</p>
        <p>Chance check: {FINAL.chance.source}. Methods: {FINAL.methods.source}.</p>
        <p>New methods: {search.source}.</p>
        <p>Retraining test: {loop.lanes.map((lane) => lane.source).join(" and ")}, corrected across lanes in {loop.holm}, under the plan in {loop.plan}.</p>
      </footer>
    </div>
  );
}
