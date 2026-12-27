import type { Metadata } from "next";
import { Checker } from "../numbers/checker";

export const metadata: Metadata = {
  title: "Read the numbers in a plan PDF | Zonara",
};

export default function PlansPage() {
  return (
    <main className="narrow">
      <Checker startWithPdf />
    </main>
  );
}
