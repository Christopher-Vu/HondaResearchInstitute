"use client";

import { AnimatePresence, MotionConfig, motion } from "motion/react";
import { useCallback, useEffect, useState } from "react";
import { usePresenterChannel, type PresenterMessage } from "./channel";
import { STAGE_HEIGHT, STAGE_WIDTH, Stage } from "./Stage";
import type { Slide } from "./types";
import { useDeckNavigation, useIdleCursor, useShortcut } from "./useDeckNavigation";

export const PRESENTER_CHANNEL = "deck-presenter";

function toggleFullscreen() {
  if (document.fullscreenElement) void document.exitFullscreen();
  else void document.documentElement.requestFullscreen();
}

function openPresenterWindow() {
  window.open("/presenter", "deck-presenter", "popup,width=1100,height=700");
}

/** Every slide at its last beat with no motion, hidden on screen and shown by Cmd+P, one slide per page. */
function PrintableDeck({ slides }: { slides: readonly Slide[] }) {
  return (
    <div inert className="pointer-events-none invisible fixed top-0 left-0 -z-10 print:visible print:static print:z-auto">
      {slides.map((slide) => (
        <section key={slide.id} className="deck-print-page relative overflow-hidden bg-paper text-ink" style={{ width: STAGE_WIDTH, height: STAGE_HEIGHT }}>
          <slide.Content step={slide.notes.length - 1} direction={1} printing />
        </section>
      ))}
    </div>
  );
}

export function Deck({ slides }: { slides: readonly Slide[] }) {
  const { position, direction, startedAt, advance, retreat } = useDeckNavigation(slides.map((slide) => slide.notes.length));
  const cursorIsIdle = useIdleCursor();
  useShortcut("f", toggleFullscreen);
  useShortcut("p", openPresenterWindow);

  const [helloCount, setHelloCount] = useState(0);
  const handleMessage = useCallback(
    (message: PresenterMessage) => {
      const actions: Record<PresenterMessage["type"], () => void> = {
        next: advance,
        previous: retreat,
        hello: () => setHelloCount((count) => count + 1),
        position: () => {},
      };
      actions[message.type]();
    },
    [advance, retreat],
  );
  const send = usePresenterChannel(PRESENTER_CHANNEL, handleMessage);
  useEffect(() => {
    send({ type: "position", position, startedAt });
  }, [position, startedAt, helloCount, send]);

  const slide = slides[position.index];

  return (
    <MotionConfig reducedMotion="user">
      <div
        className="print:hidden"
        style={{ cursor: cursorIsIdle ? "none" : "default" }}
        onClick={advance}
        onContextMenu={(event) => {
          event.preventDefault();
          retreat();
        }}
      >
        <Stage>
          <AnimatePresence mode="wait" initial={false}>
            <motion.div
              key={slide.id}
              className="absolute inset-0"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.25, ease: [0.22, 1, 0.36, 1] }}
            >
              <slide.Content step={position.step} direction={direction} printing={false} />
            </motion.div>
          </AnimatePresence>
        </Stage>
      </div>
      <PrintableDeck slides={slides} />
    </MotionConfig>
  );
}
