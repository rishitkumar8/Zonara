import type { Metadata } from "next";
import { Checker } from "./checker";

export const metadata: Metadata = {
  title: "Check numbers from your plans | Zonara",
};

export default function NumbersPage() {
  return (
    <main className="narrow">
      <Checker />
    </main>
  );
}
