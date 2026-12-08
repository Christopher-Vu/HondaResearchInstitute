"use client";

import { MaskedLines, Reveal } from "@/deck/Reveal";
import type { BeatProps, Slide } from "@/deck/types";
import { IntervalChart, RepairBars, SlopeChart } from "./Charts";
import { facts } from "./facts";

/** A frame from the explainer video's 3D scene, rendered without its text (explainer/video, `clean` prop). */
function Still({ name, className = "" }: { name: string; className?: string }) {
  // eslint-disable-next-line @next/next/no-img-element
  return <img src={`/stills/${name}.jpg`} alt="" className={`absolute inset-0 size-full object-cover ${className}`} />;
}

function Source({ children }: { children: string }) {
  return <p className="deck-source absolute bottom-16 left-24">{children}</p>;
}

function Opening({ step, printing }: BeatProps) {
  return (
    <div className="absolute inset-0">
      <Still name="pile" />
      <div className="absolute bottom-28 left-24">
        <MaskedLines className="deck-poster" lines={[`${facts.failing.value} failed drives`]} show printing={printing} />
        <Reveal show={step >= 1} printing={printing} className="deck-headline mt-10 text-muted">
          Which ones share a cause?
        </Reveal>
      </div>
    </div>
  );
}

const WAYS = [
  { still: "behaviour", name: "Behaviour", what: "Speed, braking, distance to things" },
  { still: "activations", name: "Activations", what: "The network's internal numbers" },
  { still: "captions", name: "Captions", what: "A sentence about the last camera frames" },
] as const;

function Ways({ step }: BeatProps) {
  const way = WAYS[Math.min(step, WAYS.length - 1)];
  return (
    <div className="absolute inset-0">
      <Still key={way.still} name={way.still} />
      <div className="absolute bottom-28 left-24">
        <p className="deck-headline">{way.name}</p>
        <p className="deck-body mt-6 text-muted">{way.what}</p>
      </div>
      <p className="deck-body absolute right-24 bottom-28 text-accent">People in the road</p>
    </div>
  );
}

function AnswerKey({ step, printing }: BeatProps) {
  return (
    <div className="absolute inset-0">
      <Still name="roads" />
      <p className="deck-headline absolute top-24 left-24">One road driven twice</p>
      <Reveal show={step >= 1} printing={printing} className="deck-body absolute bottom-28 left-24 text-accent">
        Far more failures when changed means a known cause
      </Reveal>
      <Source>Fail2Drive paired routes</Source>
    </div>
  );
}

function Sealed({ step, printing }: BeatProps) {
  return (
    <div className="absolute inset-0">
      <Still name="sealed" />
      <p className="deck-headline absolute top-24 left-24">About 200 tries ran mostly on SimLingo</p>
      <Reveal show={step >= 1} printing={printing} className="deck-body absolute bottom-28 left-24 text-accent">
        UniAD stayed sealed until the rules were tagged
      </Reveal>
    </div>
  );
}

function SealedResult({ step, printing }: BeatProps) {
  return (
    <div className="absolute inset-0 flex flex-col justify-center gap-10 px-24">
      <p className="deck-headline">Only captions cleared behaviour on the sealed model</p>
      <IntervalChart show={step >= 1 || printing} />
      <Source>{facts.sealedResult.source}</Source>
    </div>
  );
}

function Vanished({ step }: BeatProps) {
  const read = step >= 1 ? facts.vanished.final : facts.vanished.interim;
  return (
    <div className="absolute inset-0">
      <Still key={step} name={step >= 1 ? "cluster16" : "cluster14"} />
      <div className="absolute top-24 right-24 text-right">
        <p className="deck-body text-muted">People in the road, one activation view</p>
        <p className={`deck-figure mt-6 ${step >= 1 ? "text-ink" : "text-accent"}`}>{read.score.toFixed(2)}</p>
        <p className="deck-body mt-6 text-muted">
          {step >= 1 ? "Final" : "Interim"} read, {read.failures} failures
        </p>
      </div>
    </div>
  );
}

function Chance({ step, printing }: BeatProps) {
  return (
    <div className="absolute inset-0 flex flex-col justify-center gap-8 px-24">
      <p className="deck-headline">The searched finalists fell below chance</p>
      <p className="deck-body text-muted">Score divided by random groups, added after the sealed read. No row clears chance after correction.</p>
      <SlopeChart across={step >= 1 || printing} />
      <Source>{facts.chance.source}</Source>
    </div>
  );
}

function Repair({ step, printing }: BeatProps) {
  return (
    <div className="absolute inset-0 flex flex-col justify-center gap-8 px-24">
      <p className="deck-headline">Retraining on the groups changed nothing measurable</p>
      <RepairBars />
      <Reveal show={step >= 1} printing={printing} className="deck-body text-muted">
        Difference {facts.repair.difference}, PlanT, 34 routes under 15 seeds
      </Reveal>
    </div>
  );
}

function Lessons({ step, printing }: BeatProps) {
  return (
    <div className="absolute inset-0 flex flex-col justify-center gap-14 px-24">
      <MaskedLines className="deck-headline" lines={["Test on a model nobody has looked at."]} show printing={printing} />
      <Reveal show={step >= 1} printing={printing} className="deck-headline">
        Draw the chance line beside the baseline.
      </Reveal>
    </div>
  );
}

const LIMITS = ["27 failing routes in two causes", "42 intervals with no correction", "One commercial language model", "Simulation only"];

function Limits({ step, printing }: BeatProps) {
  return (
    <div className="absolute inset-0 flex flex-col justify-center gap-10 px-24">
      {LIMITS.map((line, k) => (
        <Reveal key={line} show={step >= k} printing={printing} className="deck-headline text-muted first:text-ink">
          {line}
        </Reveal>
      ))}
    </div>
  );
}

const NEXT = ["Fresh traffic seeds on SimLingo, starting", "Retraining TransFuser++, partly driven", "A check on normal driving"];

function Next({ step, printing }: BeatProps) {
  return (
    <div className="absolute inset-0 flex flex-col justify-center gap-10 px-24">
      {NEXT.map((line, k) => (
        <Reveal key={line} show={step >= k} printing={printing} className="deck-headline">
          {line}
        </Reveal>
      ))}
    </div>
  );
}

function Close({ printing }: BeatProps) {
  return (
    <div className="absolute inset-0">
      <Still name="close" />
      <MaskedLines className="deck-headline absolute bottom-28 left-24" lines={["A few are sorted and most are still grey."]} show printing={printing} />
      <Source>Every figure and its source: explainer/facts.md</Source>
    </div>
  );
}

export const slides: readonly Slide[] = [
  { id: "opening", seconds: 20, Content: Opening, notes: ["Each dot is a drive where UniAD failed in simulation: 837 of them.", "Some share a cause, and nothing tells you which."] },
  { id: "ways", seconds: 45, Content: Ways, notes: ["First way: group by what the car did, which a fleet already logs.", "Second: group by the network's internal numbers, its activations.", "Third: describe the last camera frames in a sentence, then group the sentences."] },
  { id: "answer-key", seconds: 25, Content: AnswerKey, notes: ["Fail2Drive drives each road twice, once with one thing changed.", "A failure only on the changed road has a known cause."] },
  { id: "sealed", seconds: 25, Content: Sealed, notes: ["We tried about two hundred activation versions, mostly on SimLingo.", "UniAD stayed sealed until the methods and scoring were tagged."] },
  { id: "result", seconds: 30, Content: SealedResult, notes: ["Captions beat behaviour on the sealed model: +0.048, range 0.010 to 0.114.", "No activation view cleared it. The two averages tie behaviour and also tie the captions."] },
  { id: "vanished", seconds: 25, Content: Vanished, notes: ["At the interim read one view looked like a winner, from a single group of 14.", "With all 16 failures in, it fell to 0.07."] },
  { id: "chance", seconds: 30, Content: Chance, notes: ["This check came after the read, so it describes rather than tests.", "The finalists fell below random groups on UniAD. Captions held their ratio, but no row clears chance after correcting for 16 comparisons, and unsearched baselines fell too, so the cause is open."] },
  { id: "repair", seconds: 25, Content: Repair, notes: ["We retrained PlanT on scenarios written from the caption groups.", "88.0 against 87.1 percent, within noise. Generic retraining reached 83.7 percent, also within noise."] },
  { id: "lessons", seconds: 20, Content: Lessons, notes: ["A method chosen on one model needs a model nobody has looked at.", "And a baseline needs a chance line beside it."] },
  { id: "limits", seconds: 25, Content: Limits, notes: ["The sealed test rests on two causes and 27 failing routes.", "None of the 42 intervals is corrected for the others.", "Captions rely on one commercial language model.", "Everything ran in simulation."] },
  { id: "next", seconds: 20, Content: Next, notes: ["H27 reruns SimLingo on fresh traffic seeds 27 to 29; the drives are starting.", "The TransFuser++ retraining test is partly driven.", "Both retraining tests still need the Bench2Drive check on normal driving."] },
  { id: "close", seconds: 15, Content: Close, notes: ["Back to the dots: a few sort into place, and most stay grey."] },
];
