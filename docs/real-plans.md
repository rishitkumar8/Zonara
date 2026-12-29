# Three real plans, for private checking only

Everything Zonara has read so far is made up. Real plans show how far that is from the real world. This
page says where to find them, how to choose, what to write down, and what not to do with them.

**These plans are only for checking.** They must never be used for training, for new word patterns, or
for the made-up applications. They must not be uploaded to any AI service, this repository, or the
website.

## Where to look

All sources are official City of Seattle pages, opened on 27 December 2026.

| Source | What it has | Good to know |
| --- | --- | --- |
| [Design entries for pre-approved backyard cottages](https://seattle.gov/opcd/current-projects/encouraging-backyard-cottages) | In 2020 the city asked designers for cottage plans. Many entries are public PDFs named `DADU_Submission` and a number | **Start here.** The project page does not list the files, so use the search below |
| [Research a Project](https://www.seattle.gov/sdci/resources/research-a-project) | The city's own guide to permit records, and the links to search them | Most construction plans are not online. The page explains how to ask for one in writing |
| [Permit search](https://services.seattle.gov/portal/Cap/CapHome.aspx?module=DPDPermits&TabName=DPDPermits) | Permits by number or address | Shows real addresses and owners. Do not write those down |
| [Building Permits open data](https://data.seattle.gov/d/76t5-zqzr) | A table of permits, in the public domain. Filter the description by "DADU" | Finds permits. It has no drawings |

### Search, step by step

1. In a search engine, type `site:seattle.gov DADU_Submission "lot coverage"`.
2. Open only results on `seattle.gov`. Check the address bar before you trust the file.
3. Look through the pages in the browser. Use the checklist below before you save anything.
4. To find other layouts, change the last words to `"rear yard"`, `"roof pitch"` or `"site plan"`.

Open files one at a time, by hand. Do not write a script that downloads all of them.

## Three to start with

An automatic page reader opened these. **A person has not checked them yet.** Open each one and use the
checklist. If one fails, take another from the search.

| | Entry | Why it is useful | Watch out |
| --- | --- | --- | --- |
| A | [Submission 054](https://www.seattle.gov/Documents/Departments/OPCD/OngoingInitiatives/EncouragingBackyardCottages/DADU_Submission054.pdf) | Site plan with lot size, coverage, setbacks, height, roof pitch and the gap between buildings | Has two versions of the cottage. Make one record for each, or choose one |
| B | [Submission 120](https://www.seattle.gov/documents/departments/opcd/ongoinginitiatives/encouragingbackyardcottages/dadu_submission120.pdf) | A sheet with lot calculations, and another layout | A studio, so it may give no number of bedrooms. No roof pitch was found |
| C | [Submission 163](https://www.seattle.gov/documents/departments/opcd/ongoinginitiatives/encouragingbackyardcottages/dadu_submission163.pdf) | Three sizes and several site layouts | Has a copyright notice that asks for written permission. Look, and do not share |

## Is this plan useful?

- [ ] It is on a `seattle.gov` page that anyone can open without signing in.
- [ ] It is a detached cottage on a lot with a house.
- [ ] You can read the numbers at normal zoom.
- [ ] It names at least eight of our 16 fields, such as "lot coverage" or "side setback".
- [ ] It has a site plan and at least one floor plan or side view.
- [ ] It looks different from the other two: another designer, another sheet layout, other words.

Plans with a marketing page and few dimensions are not useful.

## What to write down

Copy [real-plan-record.yaml](real-plan-record.yaml) once for each plan:

    mkdir -p private/real-plans
    cp docs/real-plan-record.yaml private/real-plans/plan-a.yaml

- Write the source link, the day you opened it, the city's number for the document and its pages.
- For each field, write the value, the exact words, the page, and whether you are sure.
- Fill in the values **yourself, from the page, before any reader sees the plan**. Otherwise you may
  copy the reader's mistakes.
- Leave a field empty if the plan does not say it. An empty field is a correct answer too.
- "Required" or "allowed" is a limit. Write down what is planned.

**Never write down** a name, phone number, email address, signature, home address or parcel number.

## Check the readers with them

You do not send the plans to anyone, not even in a chat with Claude.

1. Save each PDF in `private/real-plans/` on your own computer, as `plan-a.pdf`, `plan-b.pdf` and
   `plan-c.pdf`. If one has more than 20 pages, print only the useful pages to a new PDF.
   If one is larger than 4 MB, make a smaller copy as the website does, in the folder `web/`:
   `node scripts/shrink.ts < large.pdf > plan-a.pdf`.
2. Fill in one record for each plan, as above. Put `sure: yes` only where you compared the page yourself,
   and fill in `by_me_on` when you have finished.
3. Run this on your own computer. It needs no internet connection:

       python scripts/check_real_plans.py

4. It writes `private/real-plans/report.md`. For each plan: could the text be read, how many fields were
   found, and which of the values that you checked were right. It has no words, values or pictures from the plan.
5. Read the report. Then you can share that report, and nothing else from the folder.

A value that you did not check is only "found, but not checked by you". It is never called right.

## Copyright and privacy

This is general information, not legal advice.

- **Public does not mean free to reuse.** The city's guide for these entries says that designers keep
  the copyright to their plans.
- Looking at a public plan and noting facts such as a height for your own checking is low risk. Sharing
  the pages, or pictures of them, is different.
- **Ask the designer for written permission** before you publish, commit, share or show any page,
  drawing or screenshot. That includes a portfolio, a video and a slide.
- Reports may say "real plan A: 9 of 12 values found". They must not show the drawing or say who drew it.
- `private/` is in `.gitignore`, and a test checks that. Do not use `git add -f` there.
- If a designer or the city asks you to delete a file, delete it.
