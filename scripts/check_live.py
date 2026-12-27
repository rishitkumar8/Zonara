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


def fetch(path: str, body: bytes | None = None) -> bytes:
    headers = {"content-type": "application/json", "user-agent": "zonara-live-check"}
    request = urllib.request.Request(SITE + path, data=body, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def check() -> None:
    for path in ("/", "/numbers", "/plans"):
        if b"Zonara" not in fetch(path):
            raise ValueError(f"{path} does not look like Zonara")
    report = json.loads(fetch("/api/check", SAMPLE.read_bytes()))
    problems = {r["rule_id"] for r in report["results"] if r["status"] == "problem found"}
    if problems != EXPECTED:
        raise ValueError(f"expected problems {sorted(EXPECTED)}, got {sorted(problems)}")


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
