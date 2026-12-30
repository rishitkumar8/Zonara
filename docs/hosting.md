# Where to host the API for free

**Since 23 December 2026 the live site uses Vercel.** Render still runs as the way back.

Checked on 23 December 2026. Limits change, so check the linked pages again before relying on them.

## Recommendation

Use Vercel's Hobby plan, and keep Render ready. Test PDF reading there separately before the upload
is turned on. Vercel has more memory and processor time for each request, and does not stop for a minute-long
restart. It still has cold starts, so it is not a server that never sleeps.

## Limits that matter

| | Vercel Hobby | Render Free |
| --- | --- | --- |
| Price | Free | Free |
| Memory and processor | [2 GB, 1 vCPU](https://vercel.com/docs/functions/limitations) | [512 MB, 0.1 CPU](https://render.com/docs/compute-plans) |
| Longest request | 300 seconds | Not checked |
| Largest upload | 4.5 MB | Not checked |
| Largest reply | 4.5 MB | Not checked |
| Size of the code and packages | 500 MB for Python | Not checked |
| When nobody visits | Can start cold. [Vercel shortens this](https://vercel.com/docs/fluid-compute), and production is pre-warmed | [Stops after 15 minutes, then takes about a minute](https://render.com/docs/free) |
| Monthly allowance | [4 hours of processor time, 360 GB-hours of memory, 1 million calls](https://vercel.com/docs/plans/hobby) | 750 hours |
| Past the allowance | [Can be paused, and does not resume by itself](https://vercel.com/docs/limits/fair-use-guidelines) | Suspended until next month |
| Permitted use | [Personal or non-commercial](https://vercel.com/legal/terms) | "Do not use them for production applications" |
| Storage | Not checked, and not needed: the API stores nothing | [Files are lost at each restart](https://render.com/docs/free) |

## Can it run PDF reading?

Not sleeping and being able to do the work are separate questions. Measured on our 2,020 sample PDFs, on
a development machine:

| | Needed | Vercel's limit |
| --- | --- | --- |
| Time to read all the text of one PDF | 3 ms typical, 12 ms at most | 300 seconds |
| Memory | 26 MB | 2 GB |
| Size of today's packages | 44 MB | 500 MB |
| Upload | Zonara already refuses PDFs over 4 MB | 4.5 MB |

So the present approach fits. Three things could change that: a larger model library on day 3, dense real
plans on day 6, and turning pages into pictures. Long jobs do not belong in either service.

**Since then:** real plans are much slower than the samples. The slowest of 40 public ones took 5.8 seconds on
Vercel, within the 10 seconds of processor time that a PDF gets ([details](real-plan-reading.md)).

## Speed, measured

Each host answered 20 requests to `/check` for the same project, sent one after another from the same
machine. The answers were identical. That machine is near Vercel's Washington, D.C. region, so part of
Vercel's lead is distance. Visitors elsewhere will see other times. The quiet spell was measured once.

| | Vercel | Render |
| --- | --- | --- |
| Middle time, awake | 0.18 s | 0.43 s |
| Slowest, awake | 0.39 s | 0.52 s |
| First request after a quiet half hour | 1.7 s | Failed with error 502 after 0.8 s. The next request took 12.4 s |

## Trade-offs

- The website and the API would share one Vercel allowance. If the API used it up, both could be paused.
- Vercel can run several copies of the API. Zonara counts requests inside one copy, so its limit of 300 a
  minute does not hold there: one address sent 1,494 requests in a minute and none was refused by our code.
  Two rules in Vercel's firewall do this instead. For each address, the website allows 300 requests a minute under
  `/api/`, and the API allows 1,500 a minute except on `/health`. One short burst at each on 24 December 2026
  (India time) was refused at about 297 and 1,494 requests.
- The Hobby plan is not for commercial use. If Zonara ever earns money, it needs another home.

## Checks

Before switching: `/health` and `/check` answer without a sign-in, and give the same results as Render. Both
were confirmed on 23 December 2026.

After switching:

1. Measure the first request after a quiet half hour on two more days.
2. Check the processor time used in the Vercel dashboard after a week.
3. Before the upload is turned on, read ten sample PDFs, with one close to 4 MB. Done on 28 December 2026 on a
   private preview: [results](pdf-safety.md#where-it-runs).

To go back, point `API_URL` in the web project at Render again and redeploy.
