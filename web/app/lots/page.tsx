import type { Metadata } from "next";
import { LotFinder } from "./lot-finder";

export const metadata: Metadata = {
  title: "Find your lot | Zonara",
};

export default function LotsPage() {
  return (
    <main className="narrow">
      <LotFinder />
    </main>
  );
}
