import figures from "./figures.json";

/** Every figure the deck shows. Sources live beside each block in explainer/deck/slides/figures.json and explainer/facts.md. */
export const facts = {
  failing: { value: "837", source: "UniAD final read: 837 failing of 1,198 routes (docs/research/comparison-table.md)" },
  ...figures,
};
