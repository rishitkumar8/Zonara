import { Checker } from "./checker";

export default function Home() {
  return (
    <>
      <header className="site-header">
        <p className="brand">Zonara</p>
        <a href="https://github.com/rishitkumar8/Zonara">Code on GitHub</a>
      </header>
      <main>
        <Checker />
      </main>
      <footer>
        Zonara is a portfolio project. It is not affiliated with the City of Seattle, and its
        results are not city approval or legal advice.
      </footer>
    </>
  );
}
