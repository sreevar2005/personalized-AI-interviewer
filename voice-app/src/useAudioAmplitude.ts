import { useCallback, useEffect, useRef } from "react";

/**
 * Reads live amplitude (RMS, 0..1) from a given <audio> element via
 * an AnalyserNode. Updates a ref every animation frame — no React re-renders.
 *
 * Usage:
 *   const { amplitudeRef, prepare } = useAudioAmplitude();
 *   await prepare(audioEl);          // call inside a user-gesture handler
 *   audioEl.src = url;  audioEl.play();
 *   // Read amplitudeRef.current any time (e.g. inside useFrame).
 */
export function useAudioAmplitude() {
  const amplitudeRef = useRef(0);

  const ctxRef = useRef<AudioContext | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const dataRef = useRef<Uint8Array | null>(null);
  const attachedElRef = useRef<HTMLAudioElement | null>(null);
  const rafRef = useRef<number | null>(null);

  const tick = useCallback(() => {
    const a = analyserRef.current;
    const d = dataRef.current;
    if (a && d) {
      a.getByteTimeDomainData(d);
      // RMS over the time-domain samples (centered at 128).
      let sum = 0;
      for (let i = 0; i < d.length; i++) {
        const v = (d[i] - 128) / 128;
        sum += v * v;
      }
      amplitudeRef.current = Math.sqrt(sum / d.length);
    } else {
      amplitudeRef.current = 0;
    }
    rafRef.current = requestAnimationFrame(tick);
  }, []);

  /** Lazy-create the AudioContext + analyser, then resume if needed.
   *  MUST be called inside a user-gesture handler (browser autoplay policy). */
  const prepare = useCallback(async (audioEl: HTMLAudioElement) => {
    if (!ctxRef.current) {
      const Ctx =
        window.AudioContext ||
        (window as unknown as { webkitAudioContext: typeof AudioContext })
          .webkitAudioContext;
      ctxRef.current = new Ctx();
      analyserRef.current = ctxRef.current.createAnalyser();
      analyserRef.current.fftSize = 256;
      analyserRef.current.smoothingTimeConstant = 0.75;
      dataRef.current = new Uint8Array(analyserRef.current.frequencyBinCount);
    }

    // createMediaElementSource may only be called ONCE per element.
    if (attachedElRef.current !== audioEl) {
      const source = ctxRef.current.createMediaElementSource(audioEl);
      source.connect(analyserRef.current!);
      analyserRef.current!.connect(ctxRef.current.destination);
      attachedElRef.current = audioEl;
    }

    if (ctxRef.current.state === "suspended") {
      await ctxRef.current.resume();
    }
  }, []);

  useEffect(() => {
    rafRef.current = requestAnimationFrame(tick);
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [tick]);

  return { amplitudeRef, prepare };
}
