/** Does what the browser does with a large PDF: node scripts/shrink.ts < plan.pdf > smaller.pdf */
import { readFileSync, writeFileSync } from "node:fs";
import { withoutPictures } from "../app/plans/shrink.ts";

console.log = console.warn = () => {}; // the PDF library reports unusual numbers there
writeFileSync(1, await withoutPictures(new Uint8Array(readFileSync(0)).buffer));
