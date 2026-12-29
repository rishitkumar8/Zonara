"""Checks the live city map service with public buildings. This is not part of the automated tests.

    python scripts/check_city_service.py

It searches each address, gets the lot, and compares the parcel number and area with the ones in
tests/city/expected.json. A difference is not always a mistake: the city updates its lots.

--save records the service's replies in tests/city/replies.json, for the automated tests.
"""

import argparse
import json
import sys
import time
import urllib.request
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from zonara.addresses import find  # noqa: E402
from zonara.city_map import CityMapError  # noqa: E402
from zonara.lots import NoLot, find_lot  # noqa: E402

SAVED = ROOT / "tests" / "city"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--save", action="store_true", help="record the replies for the tests")
    save = parser.parse_args().save
    replies: dict[str, dict] = {}
    if save:
        record(replies)

    wrong = 0
    for place in json.loads((SAVED / "expected.json").read_text()):
        started = time.monotonic()
        try:
            match = next(m for m in find(place["typed"]).matches if m.exact)
            lot = find_lot(match.id).lot
            if lot is None:
                raise NoLot("The address is on more than one lot.")
        except StopIteration:
            result, good = "address not found", False
        except (CityMapError, NoLot) as error:
            result, good = str(error), False
        else:
            result = f"lot {lot.pin}, {lot.area_sqft:,} sq ft, {len(lot.parts)} part(s)"
            good = lot.pin == place["pin"] and abs(lot.area_sqft / place["area_sqft"] - 1) < 0.01
        wrong += not good
        seconds = time.monotonic() - started
        print(f"{'ok       ' if good else 'DIFFERENT'} {place['name']}: {result} ({seconds:.1f} s)")
    if save and not wrong:
        lines = [f"{json.dumps(key)}: {json.dumps(replies[key])}" for key in sorted(replies)]
        (SAVED / "replies.json").write_text("{\n" + ",\n".join(lines) + "\n}\n")
    print("Everything matches." if not wrong else f"{wrong} place(s) differ. Look at each one.")
    return bool(wrong)


def record(replies: dict[str, dict]) -> None:
    really_open = urllib.request.urlopen

    def open_and_keep(request, **options):
        body = really_open(request, **options).read()
        replies[f"{request.full_url.split('/')[-4]}?{request.data.decode()}"] = json.loads(body)
        return BytesIO(body)

    urllib.request.urlopen = open_and_keep


if __name__ == "__main__":
    sys.exit(main())
