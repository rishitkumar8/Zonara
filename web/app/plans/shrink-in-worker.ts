/** Makes a smaller copy of a PDF. Gives null if that is not possible. */
export type Shrink = (file: File, cancel?: AbortSignal) => Promise<Blob | null>;

const SHRINK_SECONDS = 30; // the slowest public plan took 3 seconds at the speed of a slow phone

/** Runs shrink.ts beside the page, so that a bad file cannot freeze the page for long. */
export const shrinkInWorker: Shrink = async (file, cancel) => {
  const late = AbortSignal.timeout(SHRINK_SECONDS * 1000);
  const stop = cancel ? AbortSignal.any([late, cancel]) : late;
  // The browser only downloads the PDF library now, when a large file needs it.
  const worker = new Worker(new URL("./shrink.worker.ts", import.meta.url), { type: "module" });
  try {
    return await new Promise<Blob | null>((resolve) => {
      worker.onmessage = ({ data }: MessageEvent<Blob | null>) => resolve(data);
      worker.onerror = () => resolve(null);
      if (stop.aborted) resolve(null);
      stop.addEventListener("abort", () => resolve(null));
      worker.postMessage(file);
    });
  } finally {
    worker.terminate();
  }
};
