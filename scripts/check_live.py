"""Check that the live site and API work. GitHub runs this on a schedule and emails us if it fails."""

import json
import sys
import time
import urllib.request
from pathlib import Path

SITE = "https://zonara-six.vercel.app"
SAMPLE = Path(__file__).parent.parent / "samples" / "cottage.json"
EXPECTED = {"lot_coverage", "rear_setback"}
TRIES = 4  # the free API server can take a minute to wake
LIBRARY = {"address": "5614 22nd Ave NW", "pin": "2767700235"}  # a public building


def fetch(path: str, body: bytes | None = None) -> bytes:
    headers = {"content-type": "application/json", "user-agent": "zonara-live-check"}
    request = urllib.request.Request(SITE + path, data=body, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def check() -> None:
    for path in ("/", "/numbers", "/plans", "/lots"):
        if b"Zonara" not in fetch(path):
            raise ValueError(f"{path} does not look like Zonara")
    report = json.loads(fetch("/api/check", SAMPLE.read_bytes()))
    problems = {r["rule_id"] for r in report["results"] if r["status"] == "problem found"}
    if problems != EXPECTED:
        raise ValueError(f"expected problems {sorted(EXPECTED)}, got {sorted(problems)}")
    check_lot()


def check_lot() -> None:
    """This also fails when the city's map service is down, and the rest of the site can still work."""
    question = json.dumps({"text": LIBRARY["address"]}).encode()
    matches = json.loads(fetch("/api/addresses", question))["matches"]
    address = next((match["id"] for match in matches if match["exact"]), None)
    if address is None:
        raise ValueError("the address search did not find the library")
    answer = json.loads(fetch("/api/lot", json.dumps({"address_id": address}).encode()))
    if not answer["lot"] or answer["lot"]["pin"] != LIBRARY["pin"]:
        raise ValueError("the library is on another lot than expected")


def main() -> int:
    for attempt in range(1, TRIES + 1):
        try:
            check()
        except (OSError, ValueError, KeyError) as error:
            print(f"Try {attempt} of {TRIES} failed: {error}")
            if attempt < TRIES:
                time.sleep(20)
        else:
            print("The live site works.")
            return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
