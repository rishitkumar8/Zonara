import { withoutPictures } from "./shrink.ts";

console.log = console.warn = () => {}; // the PDF library can write numbers from the plan there

self.onmessage = async ({ data }: MessageEvent<File>) => {
  try {
    self.postMessage(new Blob([await withoutPictures(await data.arrayBuffer())]));
  } catch {
    self.postMessage(null); // damaged, locked, or too large for this device
  }
};
