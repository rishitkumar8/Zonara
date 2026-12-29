import "@fontsource-variable/public-sans";
import "@fontsource/barlow-semi-condensed/600.css";
import "@fontsource/barlow-semi-condensed/700.css";
import "./globals.css";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Zonara: plan a Seattle backyard cottage that passes zoning",
  description:
    "Draw a backyard cottage on your lot and check it against ten Seattle zoning rules as you move it.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="site-header">
          <Link href="/" className="brand">
            Zonara
          </Link>
          <nav>
            <Link href="/">Planner</Link>
            <Link href="/lots">Find your lot</Link>
            <Link href="/plans">Read a PDF</Link>
            <Link href="/numbers">Check my numbers</Link>
            <a href="https://github.com/rishitkumar8/Zonara">GitHub</a>
          </nav>
        </header>
        {children}
        <footer>
          Zonara is a portfolio project. It is not affiliated with the City of Seattle, and its
          results are not city approval or legal advice.
        </footer>
      </body>
    </html>
  );
}
