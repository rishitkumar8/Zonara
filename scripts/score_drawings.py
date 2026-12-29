"""Read public architect drawings, and compare what was found with the values written down by hand.

    python scripts/score_drawings.py FOLDER            # FOLDER has the PDFs, such as d007.pdf
    python scripts/score_drawings.py FOLDER --save     # also write evaluation/drawings/results.json

evaluation/drawings/truth.json has the address of each PDF and its true values. The PDFs belong to
their designers, so they are not in this repository. Each one is read twice in a process of its own
with 400 MB of memory: once with the limits of the website, and once without the limits on size and
pages and with 60 seconds instead of 10, to see what is inside. docs/real-plan-reading.md

As on the website, a file over the size limit first loses its pictures. That needs Node.js and the
packages of web/.
"""

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from zonara.reading import MAX_BYTES  # noqa: E402

SHRINK = ["node", "--no-warnings", str(ROOT / "web" / "scripts" / "shrink.ts")]
FILES = ROOT / "evaluation" / "drawings"
READ = """
import json, resource, sys
from zonara import pdf_text, reading, upload, worker
if sys.argv[1] == "open":
    worker.CPU_SECONDS = 60
    for module in (worker, reading, upload, pdf_text):
        for name in ("MAX_BYTES", "MAX_PAGES"):
            if hasattr(module, name):
                setattr(module, name, 10**9)
worker.limit_this_process()
reply = worker.read(sys.stdin.buffer.read())
used = resource.getrusage(resource.RUSAGE_SELF)
fields = reply.reading.prediction.fields if reply.reading else {}
print(json.dumps({
    "problem": reply.problem and reply.problem.value,
    "seconds": round(used.ru_utime + used.ru_stime, 1),
    "megabytes": worker._most_memory(),
    "found": {n: str(f.reading.value) if n == "application_date" else f.reading.value
              for n, f in fields.items() if f.status == "found"},
    "unclear": [n for n, f in fields.items() if f.status in ("ambiguous", "unsupported")],
}))
"""


def read(path: Path, limits: str) -> dict:
    command = [sys.executable, "-c", READ, limits]
    data = path.read_bytes()
    if limits == "live" and len(data) > MAX_BYTES:
        data = subprocess.run(SHRINK, input=data, stdout=subprocess.PIPE, check=True).stdout
    done = subprocess.run(command, input=data, capture_output=True, cwd=ROOT)
    if done.returncode:  # stopped by the operating system
        return {"problem": "too_slow" if done.returncode == -24 else "failed"}
    return json.loads(done.stdout)


def judge(truth: dict, field: str, value) -> str:
    """right, debatable or wrong. The rules for values that the list does not name are here too."""

    def one_of(values: list) -> bool:
        if isinstance(value, str):
            return value in values
        return any(not isinstance(one, str) and abs(value - one) <= 0.02 for one in values)

    known = truth.get(field, {})
    area = truth.get("cottage_sqft", {})
    if one_of(known.get("ok", [])):
        return "right"
    if one_of(known.get("debatable", [])):
        return "debatable"
    if field == "application_date" and value.startswith("2020-02"):
        return "debatable"  # the date of the drawings
    if field == "total_floor_sqft" and one_of(area.get("ok", []) + area.get("debatable", [])):
        return "debatable"  # the total of the cottage alone
    return "debatable" if field == "adus" and value == 1 else "wrong"


def count(plans: dict, results: dict, limits: str) -> dict:
    total = {"read": 0, "right": 0, "debatable": 0, "wrong": 0, "flagged": 0, "missed": 0}
    for name, plan in plans.items():
        result, truth = results[name][limits], plan["values"]
        clear = {f for f, v in truth.items() if "ok" in v and not v.get("drawn_only")}
        total["read"] += not result["problem"]
        found = result.get("found", {})
        for field, value in found.items():
            total[judge(truth, field, value)] += 1
        flagged = clear.intersection(result.get("unclear", []))
        total["flagged"] += len(flagged)
        total["missed"] += len(clear - flagged - set(found))
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description="Score the plan reader on public drawings.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--save", action="store_true")
    options = parser.parse_args()
    sets = json.loads((FILES / "truth.json").read_text(encoding="utf-8"))["sets"]
    saved = {}
    for title, plans in sets.items():
        here = {n: p for n, p in plans.items() if (options.folder / f"{n}.pdf").exists()}
        jobs = [(n, limits) for n in here for limits in ("live", "open")]
        with ThreadPoolExecutor(3) as pool:
            done = pool.map(lambda job: read(options.folder / f"{job[0]}.pdf", job[1]), jobs)
        results: dict = {n: {} for n in here}
        for (n, limits), result in zip(jobs, done, strict=True):
            results[n][limits] = result
        totals = {limits: count(here, results, limits) for limits in ("live", "open")}
        for limits, total in totals.items():
            print(f"{title}, {limits}: {len(here)} plans, {total}")
        saved[title] = {"totals": totals, "plans": results}
    if options.save:
        text = json.dumps(saved, indent=1, ensure_ascii=False) + "\n"
        (FILES / "results.json").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
