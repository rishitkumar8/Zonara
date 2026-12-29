# How Zonara handles a PDF that it cannot trust

Anyone can upload any file, so every PDF is treated as a possible problem. Each one is read in a process
of its own. If a file crashes the reader or asks for too much, only that process ends.

## The path of a PDF

```mermaid
flowchart LR
  B[Browser<br>checks type and size,<br>removes pictures over 4 MB] --> A[API<br>checks again, gives a request ID]
  A -->|PDF through a pipe| W[Worker process<br>limits first, then reads]
  W -->|JSON through a pipe| A
  A -->|checks the JSON| B
```

1. `web/app/plans/review.ts` stops empty, huge and wrong files early. This only saves time for the user.
   A file over 4 MB is opened in the user's own browser, in a worker beside the page. `shrink.ts` replaces
   each picture with one transparent dot and leaves out unused data. The worker is stopped after 30 seconds.
   The copy gets no special trust: from here on it is treated like any other file.
2. `zonara/api.py` counts the bytes as they arrive and stops at 4 MB. It checks for the PDF signature.
3. `zonara/isolated.py` starts `zonara/worker.py`. No shell is used, and nothing from the user is in the
   command. The PDF goes in through a pipe, without its name.
4. The worker first sets its own limits, and then takes the first byte of the PDF. It checks the password,
   the pages and the text, finds the values and cuts out the pictures.
5. The API checks the reply like any other input, and sends it on. Then the process is gone.

No temporary file is made anywhere, so there is none to clean up.

## The limits

| Limit | Value | Who enforces it | What the user reads |
| --- | --- | --- | --- |
| Size of the file | 4 MB | Our code, while receiving | "larger than 4 MB" |
| Size before the browser removes pictures | 50 MB | Our code, in the browser only | "larger than 50 MB" |
| Pages | 20 | Our code, in the worker | "too many pages" |
| Text | 50,000 letters | Our code, in the worker | "too much text" |
| Memory | 400 MB for each worker | **The operating system** (Linux) | "had to stop reading" or "too complex" |
| Processor time | 10 seconds | **The operating system** (Linux, macOS) | "took too long" |
| Time by the clock | 20 seconds | The API, which kills the worker | "took too long" |
| Files that the worker writes | 0 bytes | **The operating system** (Linux, macOS) | |
| Programs that the worker starts | 0, unless it runs as root | **The operating system** (Linux, macOS) | |
| Size of the reply | 4 MB | The API | "had to stop reading" |
| PDFs at the same time | 2 in each copy of the API | The API. Others wait 10 seconds | "reading other PDFs" |

A time limit in our own code is not a memory limit. A file can ask for gigabytes in under a second, long
before a clock runs out. That is why the operating system holds the memory limit.

**Windows does not have these operating system limits.** There only our own limits and the 20 seconds work.
Use Windows for development, not to host the API.
Start the API there without `--reload`, which stops Python on Windows from starting the worker.

An ordinary plan uses about 50 MB and 0.3 seconds, of which about 0.2 seconds is the start of the process.
The drawings of 41 architects took up to 5.1 seconds and 117 MB on a test computer, after the browser step. On
Vercel the slowest one takes about 6.6 seconds, added up from two parts of it ([details](real-plan-reading.md)).
One test file is 0.1 MB and grows to more than 1 GB when it is opened. The worker ends after about a second, and the
API keeps answering.

## Pages that are only pictures

Zonara cannot read words in a picture. It has no OCR. The worker looks at each page and gives it a state:

| State | When | What the user sees |
| --- | --- | --- |
| `read` | None of the others | Nothing |
| `no_text` | No readable letters, but a picture, lines or letters without names. Also when most letters have no names | A warning with the page number |
| `little_text` | Fewer than 100 visible letters, and pictures over half of the page or 500 lines | The same warning |
| `some_letters` | Words, and also 20 or more letters without names | A warning that some letters could not be read |
| `blank` | No letters, pictures or lines | Nothing |

If no page has text that can be read, the whole PDF is refused. The check runs in the worker, under the same
limits on memory and time. A page with 100,000 lines stays inside them.

**Where the numbers come from.** In the 2,220 made-up plans every page with text has at least 94 letters and no
picture, and every scan has none.

On [41 real drawings](real-plan-reading.md) with 304 pages, 41 pages in 15 plans get a warning. 29 of them have
no text that can be read, 7 have little text and 5 have some letters without names. Nobody has checked yet how
many of the warnings are needless or missing. The limit of 20 letters without names was chosen after looking at
these drawings, so they are not a test of it. A few such letters are normal, for example a bullet or a
hyphen. In one plan the lost letters were dimensions, and nothing said so before.

The PDF library leaves out some letters without names, so the real number can be higher. To try one privately, on
your own computer:

    python scripts/check_pages.py path/to/plan.pdf

It prints counts for each page, and no words from the plan.

**What it misses**

- A scan with 100 or more typed letters on it, such as several stamps, counts as read.
- A page with text and one scanned detail counts as read.
- Hidden text from another OCR program counts as text, also when that program made mistakes.
- A cover page with a large photo and a short title gets a warning that it does not need.

## When something goes wrong

| What happens | How the API knows | Status |
| --- | --- | --- |
| Empty, too large, or not a PDF | It looks at the bytes. No worker is started | 422, 413, 415 |
| Damaged, password, too many pages, no text | The worker says so | 422 |
| Too slow | The clock, or the system's signal for processor time | 504 |
| The worker crashes or runs out of memory | Its exit status | 422 |
| The worker sends nonsense, or too much | The reply does not match the format | 422 |
| All workers are busy | Nobody finished in 10 seconds | 503 |
| The user leaves or presses Cancel | The connection closes, and the worker is killed. Not on Vercel | none |

After each of these, the worker is killed if needed and collected, so none stays behind.

## The log

Each PDF gives one line: a random request ID, the outcome, the type of an error, seconds, bytes, pages and
memory. The reply has the same ID in `x-request-id`. The log never has words, values, file names or paths.

## What this does not do

- **It is not a full sandbox.** The worker is a normal process of the same user. A PDF that takes over the
  PDF library could still read files that the API can read, and could use the network. The API's keys
  and settings are not passed to it, but a process of the same user may find them in other ways.
- A stronger wall needs a container or a virtual machine for each PDF, or a filter for system calls.
- `RLIMIT_AS` limits address space, which is a little more than the memory really in use.
- The limit of two PDFs at a time counts inside one copy of the API. Vercel can run several copies.
- PDFium, the library that opens the PDFs, comes from Chromium and gets security fixes often. Keep
  `pypdfium2` up to date.

## Where it runs

| | Checked | Result |
| --- | --- | --- |
| Linux, Python 3.13 | 28 December 2026, all tests | Every limit works |
| The Docker container | 28 December 2026, on GitHub | It reads a plan, and refuses a fake one |
| Vercel, Python 3.12, a private preview | 28 December 2026, 31 uploads of made-up files | The memory and processor limits work. See below |
| Render, 512 MB | Not checked | Two workers at their limit would not fit. Set `MAX_WORKERS` to 1 before using it |

On Vercel, a readable plan took 0.4 to 0.7 seconds from outside, and one of nearly 4 MB took 1.2. The file that
grows to more than 1 GB was stopped after 0.9 seconds, and the slow one after 10. Six uploads at once gave six right answers.

**Vercel does not tell the API when a visitor leaves.** There the work goes on until it ends or a limit
stops it, so 10 seconds of processor time at most. Elsewhere the worker is killed at once.

## Run the tests

    python -m pytest tests/test_isolation.py tests/test_upload.py

They make their own files. None holds an exploit or malware.
