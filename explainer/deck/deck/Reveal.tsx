"use client";

import { motion } from "motion/react";
import type { ReactNode } from "react";

const EASE_OUT = [0.22, 1, 0.36, 1] as const;

type RevealProps = { show: boolean; printing: boolean; delay?: number; children: ReactNode; className?: string };

/** Fades and lifts content in once its beat arrives. When printing it renders the settled state with no motion. */
export function Reveal({ show, printing, delay = 0, children, className }: RevealProps) {
  if (printing) return show ? <div className={className}>{children}</div> : null;
  return (
    <motion.div
      className={className}
      initial={false}
      animate={show ? { opacity: 1, y: 0 } : { opacity: 0, y: 24 }}
      transition={{ duration: 0.6, delay: show ? delay : 0, ease: EASE_OUT }}
    >
      {children}
    </motion.div>
  );
}

/** A headline whose lines rise out of a mask, the line-reveal used across past decks. */
export function MaskedLines({ lines, show, printing, className }: { lines: readonly string[]; show: boolean; printing: boolean; className?: string }) {
  return (
    <div className={className}>
      {lines.map((line, index) => (
        <span key={line} className="block overflow-hidden pb-[0.08em]">
          <motion.span
            className="block"
            initial={false}
            animate={{ y: show || printing ? "0%" : "110%" }}
            transition={printing ? { duration: 0 } : { duration: 0.8, delay: index * 0.08, ease: EASE_OUT }}
          >
            {line}
          </motion.span>
        </span>
      ))}
    </div>
  );
}
