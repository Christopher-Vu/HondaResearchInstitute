"use client";

import { columnRows, FINAL } from "@/lib/research";
import { Clip } from "./Clip";
import { IntervalChart, VerdictLegend } from "./IntervalChart";
import { easeOut, stage } from "./useClip";

const UNIAD_PRIMARY = 0;
const rows = columnRows(FINAL.finalTable.rows, UNIAD_PRIMARY);
const STEP_MS = 520;

export function BlindModelClip() {
  return (
    <Clip
      id="clip-blind"
      title="No activation method is shown ahead on the blind model"
      duration={rows.length * STEP_MS}
      legend={<VerdictLegend />}
      caption={
        <>
          Lead over behaviour monitoring on UniAD, primary units, with 95% intervals. No method was tuned on UniAD.
          The infraction log is also ahead, by a small margin. The query-token view scores as high as the caption method, but its
          interval includes zero. The activation finalist trails.
        </>
      }
    >
      {(progress) => (
        <IntervalChart
          animated rows={rows} label="Lead over behaviour monitoring on UniAD, primary units"
          reveal={(index) => easeOut(stage(progress, index, rows.length))}
        />
      )}
    </Clip>
  );
}
