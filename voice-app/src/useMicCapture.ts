import { useCallback, useEffect, useRef } from "react";

/**
 * Mic capture for an interview loop.
 *
 *   1. Call `requestMic()` once inside a user-gesture handler — prompts permission.
 *   2. Per question: `startRecording()` → user speaks → `stopRecording()` → returns Blob.
 *   3. Call `release()` when the interview ends to free the device.
 */
export function useMicCapture() {
  const streamRef = useRef<MediaStream | null>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const mimeTypeRef = useRef<string>("audio/webm");

  function pickMimeType(): string {
    const candidates = ["audio/webm", "audio/mp4", "audio/ogg"];
    for (const m of candidates) {
      if (MediaRecorder.isTypeSupported(m)) return m;
    }
    return "";
  }

  const requestMic = useCallback(async (): Promise<void> => {
    if (streamRef.current) return;
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error("Microphone API not available in this browser.");
    }
    streamRef.current = await navigator.mediaDevices.getUserMedia({ audio: true });
    mimeTypeRef.current = pickMimeType();
  }, []);

  const startRecording = useCallback((): void => {
    const stream = streamRef.current;
    if (!stream) throw new Error("Mic not initialized — call requestMic() first.");
    if (recorderRef.current && recorderRef.current.state !== "inactive") return;

    const recorder = new MediaRecorder(
      stream,
      mimeTypeRef.current ? { mimeType: mimeTypeRef.current } : undefined,
    );
    chunksRef.current = [];

    recorder.ondataavailable = (e) => {
      if (e.data.size > 0) chunksRef.current.push(e.data);
    };
    recorder.start();
    recorderRef.current = recorder;
  }, []);

  const stopRecording = useCallback((): Promise<Blob> => {
    return new Promise((resolve, reject) => {
      const recorder = recorderRef.current;
      if (!recorder || recorder.state === "inactive") {
        reject(new Error("Not currently recording."));
        return;
      }
      recorder.onstop = () => {
        const type = recorder.mimeType || mimeTypeRef.current || "audio/webm";
        const blob = new Blob(chunksRef.current, { type });
        recorderRef.current = null;
        chunksRef.current = [];
        resolve(blob);
      };
      recorder.stop();
    });
  }, []);

  const release = useCallback(() => {
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null;
    recorderRef.current = null;
    chunksRef.current = [];
  }, []);

  // Free the mic when the component unmounts.
  useEffect(() => release, [release]);

  function pickFilename(): string {
    const m = mimeTypeRef.current;
    if (m.includes("mp4")) return "answer.mp4";
    if (m.includes("ogg")) return "answer.ogg";
    return "answer.webm";
  }

  return { requestMic, startRecording, stopRecording, release, pickFilename };
}
