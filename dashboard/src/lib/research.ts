import finalRead from "@/data/final-read.json";

export type Interval = { lead: number; low: number; high: number };
export type Verdict = "ahead" | "behind" | "tie";
export type IntervalRow = Interval & { id: string; name: string };

export const FINAL = finalRead;
const METHODS = new Map(finalRead.methods.rows.map((method) => [method.id, method]));

export function methodName(id: string): string {
  return METHODS.get(id)?.name ?? id;
}

export function toInterval([lead, low, high]: number[]): Interval {
  return { lead, low, high };
}

export function verdictOf({ low, high }: Interval): Verdict {
  if (low > 0) return "ahead";
  if (high < 0) return "behind";
  return "tie";
}

export const VERDICT_TEXT: Record<Verdict, string> = {
  ahead: "ahead of behaviour monitoring",
  behind: "behind behaviour monitoring",
  tie: "a tie with behaviour monitoring",
};

const isNegative = (value: number) => value < 0 || Object.is(value, -0);

// Printed exactly as docs/research/comparison-table.md prints it, with a true minus sign.
export function signedLead(value: number): string {
  return `${isNegative(value) ? "−" : "+"}${Math.abs(value).toFixed(3)}`;
}

export function bound(value: number): string {
  return `${isNegative(value) ? "−" : ""}${Math.abs(value).toFixed(3)}`;
}

export function formatInterval(interval: Interval): string {
  return `${signedLead(interval.lead)} [${bound(interval.low)}, ${bound(interval.high)}]`;
}

// One scale for every lead chart on the page, so a dot means the same distance everywhere.
export const LEAD_DOMAIN: [number, number] = [-0.11, 0.18];
export const LEAD_TICKS = [-0.1, -0.05, 0, 0.05, 0.1, 0.15];

export function tickLabel(tick: number): string {
  return tick === 0 ? "0" : signedLead(tick).replace(/0+$/, "");
}

export function columnRows(rows: { id: string; cells: number[][] }[], column: number): IntervalRow[] {
  return rows.map((row) => ({ id: row.id, name: methodName(row.id), ...toInterval(row.cells[column]) }));
}
