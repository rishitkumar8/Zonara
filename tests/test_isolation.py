"""Give the plan reader slow, greedy and broken files, and check that only its own process stops.

The files are made here. None of them holds an exploit: they only ask for much time or memory.
"""

import asyncio
import contextlib
import json
import os
import sys
import tempfile
import time
import zlib
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from scripts import make_test_pdfs
from zonara import api, isolated
from zonara.api import app
from zonara.isolated import read_isolated
from zonara.upload import EXPLAINED, Problem

client = TestClient(app, raise_server_exceptions=False)
FILES = make_test_pdfs.files()
CLEAR = FILES["1-clear.pdf"]
linux_only = pytest.mark.skipif(sys.platform != "linux", reason="uses the limits of Linux")


def drawing(repeated: bytes, times: int, calls: int = 1) -> bytes:
    """A valid one-page PDF that repeats a drawing step. It is small, because it is compressed."""
    steps = zlib.compress(repeated * times)
    page = zlib.compress(b"BT /F 12 Tf 72 700 Td (Lot size: 5,000 SF) Tj ET\n" + b"/X Do\n" * calls)
    parts = [
        b"<</Type/Catalog/Pages 2 0 R>>",
        b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
        b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R"
        b"/Resources<</Font<</F 5 0 R>>/XObject<</X 6 0 R>>>>>>",
        b"<</Length %d/Filter/FlateDecode>>stream\n%s\nendstream" % (len(page), page),
        b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>",
        b"<</Type/XObject/Subtype/Form/BBox[0 0 9 9]/Length %d/Filter/FlateDecode>>stream\n%s\n"
        b"endstream" % (len(steps), steps),
    ]
    file, places = b"%PDF-1.7\n", []
    for number, part in enumerate(parts, 1):
        places.append(len(file))
        file += b"%d 0 obj\n%s\nendobj\n" % (number, part)
    table = b"".join(b"%010d 00000 n \n" % place for place in places)
    end = b"trailer<</Size 7/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % len(file)
    return file + b"xref\n0 7\n0000000000 65535 f \n" + table + end


GREEDY = drawing(b"1 1 m 9 9 l S\n", 4_000_000)  # 0.1 MB that grows to more than 1 GB
SLOW = drawing(b"q Q\n", 1_000_000, calls=2_000)  # a few KB that would take minutes


def worker(monkeypatch, code: str) -> None:
    """Replace the worker with another small program."""
    monkeypatch.setattr(isolated, "WORKER", [*isolated.WORKER[:3], "-c", code])


def refused(data: bytes) -> str:
    response = client.post("/plan", content=data)
    problem = response.json()["problem"]
    status, message = EXPLAINED[Problem(problem)]
    assert (response.status_code, response.json()["detail"]) == (status, message)
    return problem


def processes() -> list[str]:
    """The children of this process, also ended ones that nobody has collected."""
    found = []
    for folder in Path("/proc").glob("[0-9]*"):
        try:
            state, parent = (folder / "stat").read_text().rsplit(")", 1)[1].split()[:2]
        except OSError:
            continue
        if int(parent) == os.getpid():
            found.append(f"{folder.name} {state}")
    return found


@pytest.fixture(autouse=True)
def nothing_stays_behind(tmp_path, monkeypatch):
    """After every test here, no process and no file is left."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    before = set(processes())
    yield
    assert set(processes()) <= before
    assert not list(tmp_path.iterdir())


# The worker reads a plan


def test_a_plan_is_read_in_another_process(caplog):
    response = client.post("/plan", content=CLEAR)
    assert response.status_code == 200
    assert response.json()["prediction"]["fields"]["height_ft"]["reading"]["value"] == 18.5
    [line] = [json.loads(record.message) for record in caplog.records if record.name == "zonara"]
    assert line["outcome"] == "read" and line["pages"] == 1 and line["bytes"] == len(CLEAR)
    assert line["request_id"] == response.headers["x-request-id"]


def test_plans_at_the_same_time_do_not_mix():
    async def read_all():
        transport = httpx.ASGITransport(app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as visitor:
            names = ["1-clear.pdf", "3-wrong-height.pdf", "10-damaged.pdf", "2-two-values.pdf"] * 2
            return await asyncio.gather(*(visitor.post("/plan", content=FILES[n]) for n in names))

    replies = asyncio.run(read_all())
    lots = [
        r.json()["prediction"]["fields"]["lot_sqft"]["reading"]["value"] if r.is_success else None
        for r in replies
    ]
    assert lots == [5000, 6100, None, 4800] * 2
    assert len({r.headers["x-request-id"] for r in replies}) == 8


# The limits


@linux_only
def test_too_much_memory_stops_only_the_worker():
    assert len(GREEDY) < 200_000
    assert refused(GREEDY) in ("crashed", "too_much_memory")
    assert client.post("/plan", content=CLEAR).status_code == 200


@linux_only
def test_too_much_processor_time_is_stopped_by_the_system(monkeypatch, caplog):
    worker(monkeypatch, "from zonara import worker; worker.CPU_SECONDS = 1; worker.main()")
    assert len(SLOW) < 20_000
    assert refused(SLOW) == "too_slow"
    assert "CpuLimit" in caplog.text


def test_too_much_time_is_stopped_by_the_clock(monkeypatch):
    monkeypatch.setattr(isolated, "SECONDS", 1)
    worker(monkeypatch, "import time; time.sleep(60)")
    started = time.monotonic()
    assert refused(CLEAR) == "too_slow"
    assert time.monotonic() - started < 5


@linux_only
def test_programs_started_by_the_worker_are_stopped_too(monkeypatch):
    monkeypatch.setattr(isolated, "SECONDS", 1)
    code = "import subprocess, sys; subprocess.run([sys.executable, '-c', '{}'])"
    worker(monkeypatch, code.format("import time; time.sleep(61)"))
    assert refused(CLEAR) == "too_slow"
    time.sleep(0.2)
    for file in Path("/proc").glob("[0-9]*/cmdline"):
        with contextlib.suppress(OSError):  # it ended while we looked
            assert b"time.sleep(61)" not in file.read_bytes()


@linux_only
def test_the_worker_has_every_limit(monkeypatch):
    code = """
import resource
from zonara import worker
worker.limit_this_process()
for kind, most in (("AS", 400 * 1024**2), ("CPU", 10), ("FSIZE", 0), ("NPROC", 0), ("CORE", 0)):
    soft, hard = resource.getrlimit(getattr(resource, "RLIMIT_" + kind))
    assert soft <= most and hard <= most + (kind == "CPU"), kind
try:
    with open("/tmp/zonara-should-not-exist", "w") as file:
        file.write("x")
except OSError:
    print('{"problem": "no_text"}')
"""
    worker(monkeypatch, code)
    assert refused(CLEAR) == "no_text"
    Path("/tmp/zonara-should-not-exist").unlink(missing_ok=True)  # open() makes an empty one


def test_a_full_server_says_so(monkeypatch):
    monkeypatch.setattr(isolated, "_slots", asyncio.Semaphore(0))
    monkeypatch.setattr(isolated, "WAIT_SECONDS", 0.05)
    response = client.post("/plan", content=CLEAR)
    assert (response.status_code, response.json()["problem"]) == (503, "busy")
    assert response.headers["retry-after"] == "60"


# A worker that goes wrong


@pytest.mark.parametrize(
    "code",
    [
        "import os; os.abort()",
        "raise SystemExit(3)",
        "raise RuntimeError('words from the plan')",
        "pass",
        "print('hello')",
        "print('{}')",
        'print(\'{"problem": "something new"}\')',
        'print(\'{"error": "/home/someone/plan.pdf", "problem": "failed"}\')',
        "import sys; sys.stdin.buffer.read(); print('x' * 5_000_000)",
    ],
)
def test_a_broken_worker_gives_a_safe_message(monkeypatch, caplog, code):
    worker(monkeypatch, code)
    assert refused(CLEAR) == "crashed"
    assert "words from" not in caplog.text and "/home" not in caplog.text


def test_a_picture_from_another_address_is_not_passed_on(monkeypatch):
    code = """
from zonara import worker
import sys
reply = worker.read(sys.stdin.buffer.read())
reply.reading.pictures["lot_sqft"] = ["https://example.com/a.png"]
print(reply.model_dump_json(warnings=False))
"""
    worker(monkeypatch, code)
    assert refused(CLEAR) == "crashed"


def test_an_unknown_error_says_nothing_about_the_server(monkeypatch, caplog):
    code = """
from zonara import worker
def broken(data):
    raise RuntimeError("secret text from /home/someone/plan.pdf")
worker.read_upload = broken
worker.main()
"""
    worker(monkeypatch, code)
    assert refused(CLEAR) == "failed"
    assert "secret" not in caplog.text and "RuntimeError" in caplog.text


def test_a_worker_that_cannot_start(monkeypatch, caplog):
    monkeypatch.setattr(isolated, "WORKER", ["/no/such/program"])
    assert refused(CLEAR) == "failed"
    assert "/no/such" not in caplog.text and "FileNotFoundError" in caplog.text


def test_the_worker_cannot_see_the_settings_of_the_api(monkeypatch):
    monkeypatch.setenv("MADE_UP_API_KEY", "12345")
    code = """
import os
print('{"problem": "%s"}' % ("empty" if "MADE_UP_API_KEY" in os.environ else "no_text"))
"""
    worker(monkeypatch, code)
    assert refused(CLEAR) == "no_text"


# A visitor who leaves


def test_the_work_stops_when_the_visitor_leaves(monkeypatch, caplog):
    worker(monkeypatch, "import time; time.sleep(60)")
    messages = [{"type": "http.request", "body": CLEAR, "more_body": False}]

    async def receive():
        if messages:
            return messages.pop()
        await asyncio.sleep(0.3)
        return {"type": "http.disconnect"}

    async def send(message):
        pass

    scope = {"type": "http", "method": "POST", "path": "/plan", "headers": [], "query_string": b""}
    started = time.monotonic()
    asyncio.run(app(scope, receive, send))
    assert time.monotonic() - started < 5
    assert '"outcome": "cancelled"' in caplog.text


def test_the_work_stops_when_the_server_stops(monkeypatch):
    worker(monkeypatch, "import time; time.sleep(60)")

    async def stop_early():
        task = asyncio.create_task(read_isolated(CLEAR))
        await asyncio.sleep(0.3)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(stop_early())


# The log


@pytest.mark.parametrize("name", FILES)
def test_the_log_has_no_text_from_the_plan(name, caplog):
    client.post("/plan", content=FILES[name], headers={"x-file-name": "my-address.pdf"})
    text = " ".join(r.message for r in caplog.records if r.name == "zonara")
    assert '"event": "plan"' in text
    for private in ("5,000", "18'", "Lot size", "MADE-UP", ".pdf", "/home", "/tmp"):
        assert private not in text


def test_the_api_never_reads_a_pdf_itself():
    assert "read_upload" not in Path(api.__file__).read_text()
    assert "read_upload" not in Path(isolated.__file__).read_text()
