import "@fontsource-variable/public-sans";
import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Zonara: check a Seattle backyard cottage",
  description: "Find zoning mistakes in a Seattle backyard-cottage plan before you apply.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
