"use client";

import { type FormEvent, useEffect, useRef, useState } from "react";
import { LotMap } from "./lot-map";
import {
  findLot,
  type Lot,
  type LotAnswer,
  type Match,
  type Matches,
  type Outcome,
  searchAddresses,
  whyNothing,
} from "./lots";

export function LotFinder() {
  const [text, setText] = useState("");
  const [found, setFound] = useState<Matches | null>(null);
  const [picked, setPicked] = useState<Match | null>(null);
  const [answer, setAnswer] = useState<LotAnswer | null>(null);
  const [busy, setBusy] = useState("");
  const [slow, setSlow] = useState(false);
  const [error, setError] = useState("");
  const request = useRef<AbortController | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const results = useRef<HTMLElement>(null);

  useEffect(() => () => request.current?.abort(), []);

  useEffect(() => {
    if (!busy) return;
    const timer = setTimeout(() => setSlow(true), 4000);
    return () => {
      clearTimeout(timer);
      setSlow(false);
    };
  }, [busy]);

  // Take keyboard and screen reader users to what is new.
  useEffect(() => {
    if (found || answer) results.current?.focus();
  }, [found, answer]);

  async function wait<T>(message: string, ask: (signal: AbortSignal) => Promise<Outcome<T>>) {
    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    setBusy(message);
    setError("");
    setAnswer(null);
    const outcome = await ask(controller.signal);
    if (controller.signal.aborted) return;
    setBusy("");
    if ("answer" in outcome) return outcome.answer;
    setError(outcome.error);
  }

  async function search(event: FormEvent) {
    event.preventDefault();
    setFound(null);
    setPicked(null);
    const matches = await wait("Searching the city's address list…", (signal) =>
      searchAddresses(text, signal),
    );
    if (matches) setFound(matches);
  }

  async function pick(match: Match, pin?: string) {
    setPicked(match);
    const lot = await wait("Getting the lot from the city's map…", (signal) =>
      findLot(match.id, pin, signal),
    );
    if (lot) setAnswer(lot);
  }

  function cancel() {
    request.current?.abort();
    setBusy("");
    setPicked(null);
    input.current?.focus();
  }

  return (
    <>
      <h1>Find your lot</h1>
      <p className="intro">
        Type a Seattle address, pick it from the city&apos;s list, and see the real shape of the lot.
      </p>
      <form onSubmit={search}>
        <fieldset aria-busy={Boolean(busy)}>
          <legend>Search for an address</legend>
          <div className="field">
            <label htmlFor="address">Street address in Seattle</label>
            <p id="address-help" className="help">
              For example, 600 4th Ave. Zonara asks the city&apos;s map service, and forgets your search
              within an hour.
            </p>
            <input
              ref={input}
              id="address"
              value={text}
              maxLength={120}
              autoComplete="off"
              aria-describedby="address-help address-error"
              aria-invalid={Boolean(error) && !picked}
              onChange={(event) => setText(event.target.value)}
            />
          </div>
          <p id="address-error" role="alert" className="field-error">
            {error}
          </p>
          <div className="actions">
            <button className="primary" disabled={Boolean(busy)}>
              Search
            </button>
            {busy && (
              <button type="button" onClick={cancel}>
                Cancel
              </button>
            )}
          </div>
          <div role="status">
            {busy && <p className="reading">{busy}</p>}
            {slow && <p className="help">The city&apos;s service is slow right now. Still trying.</p>}
          </div>
        </fieldset>
      </form>

      <section ref={results} tabIndex={-1} className="view" aria-label="Results">
        {found && !answer?.lot && (
          <MatchList found={found} picked={picked} busy={Boolean(busy)} onPick={pick} />
        )}
        {picked && answer && !answer.lot && (
          <>
            <h2>This address is on {answer.choices.length} lots</h2>
            <p>The city&apos;s map puts {picked.address} on more than one lot. Which one do you mean?</p>
            <ul className="picks">
              {answer.choices.map(({ pin, listed_as }) => (
                <li key={pin}>
                  <button type="button" onClick={() => pick(picked, pin)}>
                    <span>Lot {pin}</span>
                    <small>{listed_as ? `Listed as ${listed_as}` : "No address in the records"}</small>
                  </button>
                </li>
              ))}
            </ul>
          </>
        )}
        {answer?.lot && <LotDetails lot={answer.lot} onBack={() => setAnswer(null)} />}
      </section>
    </>
  );
}

function MatchList(props: {
  found: Matches;
  picked: Match | null;
  busy: boolean;
  onPick: (match: Match) => void;
}) {
  const { matches, left_out, searched, more } = props.found;
  return (
    <>
      <h2>{matches.length ? "Pick your address" : "No address found"}</h2>
      <p>
        {matches.length
          ? `Addresses in the city's list for “${searched}”.`
          : whyNothing(props.found)}
        {left_out && ` The search left out “${left_out}”, because the lot is the same.`}
      </p>
      <ul className="picks">
        {matches.map((match) => (
          <li key={match.id}>
            <button
              type="button"
              disabled={props.busy}
              aria-current={match.id === props.picked?.id || undefined}
              onClick={() => props.onPick(match)}
            >
              <span>
                {match.address}, Seattle {match.zip}
              </span>
              <small>{match.exact ? "Same as you typed" : "Similar to what you typed"}</small>
            </button>
          </li>
        ))}
      </ul>
      {more && <p>There are more matches. Type more of the street name to narrow the list.</p>}
    </>
  );
}

function LotDetails({ lot, onBack }: { lot: Lot; onBack: () => void }) {
  return (
    <>
      <h2>{lot.address}</h2>
      {lot.same_as_county === false && (
        <p className="notice">
          <strong>This outline may be out of date.</strong> King County&apos;s newer map no longer draws
          this lot the same way. The lot may have been split, joined or redrawn. Do not rely on the
          shape or the areas below. Look up the address in the{" "}
          <a href="https://gismaps.kingcounty.gov/parcelviewer2/">county&apos;s Parcel Viewer</a>.
        </p>
      )}
      <figure className="lot-figure">
        <LotMap lot={lot} />
        <figcaption>
          The green area is the lot, and the dot is the address. Sources: City of Seattle, Office of
          Planning and Community Development and Enterprise Data. Data provided by permission of King
          County.
        </figcaption>
      </figure>
      <dl className="lot-facts">
        <div>
          <dt>Parcel number (PIN)</dt>
          <dd>{lot.pin}</dd>
        </div>
        <div>
          <dt>Area of this outline</dt>
          <dd>{lot.area_sqft.toLocaleString("en-US")} sq ft</dd>
        </div>
        <div>
          <dt>Area in King County&apos;s records</dt>
          <dd>
            {lot.recorded_sqft ? `${lot.recorded_sqft.toLocaleString("en-US")} sq ft` : "Not listed"}
          </dd>
        </div>
        <div>
          <dt>County&apos;s address for the lot</dt>
          <dd>{lot.listed_as ?? "Not listed"}</dd>
        </div>
      </dl>
      <p className="help">
        The two areas can differ. Zonara measures the outline on the city&apos;s map, and the county
        keeps its own number.
      </p>
      {lot.parts.length > 1 && <p>This lot has {lot.parts.length} separate parts.</p>}
      {lot.same_as_county === null && (
        <p>
          Zonara could not compare this outline with King County&apos;s newer map. If the lot was split
          or changed recently, the outline may be out of date.
        </p>
      )}
      {lot.same_as_city_site === false && (
        <p className="notice">
          The city&apos;s building department draws a different outline for this site. Ask the city
          which one counts for a permit.
        </p>
      )}
      <p className="notice">
        This is a tax lot from public map data. It is not a survey or a legal boundary, and it does
        not show where you may build. Zonara has not checked any zoning rule here.
      </p>
      <div className="actions">
        <button type="button" onClick={onBack}>
          Pick another address
        </button>
      </div>
    </>
  );
}
