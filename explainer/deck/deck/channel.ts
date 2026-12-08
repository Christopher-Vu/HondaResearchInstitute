"use client";

import { useCallback, useEffect, useRef } from "react";
import type { DeckPosition } from "./types";

export type PresenterMessage =
  | { type: "position"; position: DeckPosition; startedAt: number | null }
  | { type: "next" }
  | { type: "previous" }
  | { type: "hello" };

/** One BroadcastChannel between the deck window and the presenter window, so either can drive the other. */
export function usePresenterChannel(channelName: string, onMessage: (message: PresenterMessage) => void) {
  const channelRef = useRef<BroadcastChannel | null>(null);
  const handlerRef = useRef(onMessage);

  useEffect(() => {
    handlerRef.current = onMessage;
  }, [onMessage]);

  useEffect(() => {
    const channel = new BroadcastChannel(channelName);
    channelRef.current = channel;
    channel.onmessage = (event: MessageEvent<PresenterMessage>) => handlerRef.current(event.data);
    return () => {
      channel.close();
      channelRef.current = null;
    };
  }, [channelName]);

  return useCallback((message: PresenterMessage) => channelRef.current?.postMessage(message), []);
}
