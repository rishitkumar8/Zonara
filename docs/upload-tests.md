# Test the upload by hand

Make the files first. Everything in them is made up:

    python scripts/make_test_pdfs.py test-pdfs

Start the API and the website as the [README](../README.md#run-it) describes, and open
http://localhost:3000/plans. Do it once on a computer and once in a narrow window or on a phone.

## PDFs that can be read: check and correct

| | File | What you should see |
| --- | --- | --- |
| 1 | `1-clear.pdf` | 16 numbers, all "Found". Cottage height says 18.5 ft, "Page 1: DADU height: 18'-6"", and a picture with a red frame around 18'-6" |
| 2 | `2-two-values.pdf` | "To the rear lot line" is "Not clear": it shows 5 ft and 7 ft, and Zonara does not choose. The floor area is a range. "Front" says "About 58 ft" |
| 3 | `3-wrong-height.pdf` | Cottage height says 17 ft, from "Top of the little house". It must not say 30 ft, which is the height of the cottage next door. Version 1 of the reader made that mistake |
| 4 | `4-other-words.pdf` | "No numbers found in this PDF". The numbers are there, in words that Zonara does not know. It leaves them empty and does not guess |
| 5 | `5-scan.pdf` | A message that the PDF has no text and may be a scan |
| 12 | `12-next-door-only.pdf` | Cottage height is "Not clear": "This may be about another building. Zonara did not choose." The words and the picture show 30 ft for the property next door |
| 13 | `13-text-and-scans.pdf` | "Zonara could not read pages 2 and 4", and "In 2 of 4 pages: 3 found". Lot size, rear setback and roof pitch are there. The height is on page 2, so it is "Not found" |
| 14 | `14-scan-with-page-number.pdf` | "No numbers found in this PDF", and "Zonara could not read page 1" |
| 15 | `15-some-letters-lost.pdf` | "Zonara could not read page 2", and "Zonara could not read some letters on page 1". Lot size is there |
| 16 | `16-all-letters-lost.pdf` | Refused: "It may be a scan" |
| 8 | `8-huge.pdf` | The same 16 numbers as file 1. It has about 31 MB, but nearly all of it is filler, which the browser leaves out |
| 11 | `11-eleven-pages.pdf` | 16 numbers. Up to 20 pages are allowed |
| 19 | `19-large-pictures.pdf` | The same 16 numbers as file 1, and "Zonara could not read page 2". It has 5 MB of pictures. They are missing from the small pictures beside the numbers, and the words are not |

### Correct a number

Use `3-wrong-height.pdf`.

1. Find "Cottage height". Read the words and look at the picture. They show where 17 ft comes from.
2. Open the PDF. The 30 ft in it belongs to the cottage next door. Imagine that the plan changed to 18 ft.
3. Press **Change**, type `tall` and press **Save**. You should see an error, and 17 ft should not change.
4. Type `18`, keep the unit on ft, and press **Save**.
5. Check three things. The large number is 18 ft. The label says **Changed by you**. Below it is still
   **Zonara read: 17 ft**, with the same words and picture. That is how you tell its answer from yours.
6. Press **Undo my change**. 17 ft and "Found" come back. Then change it to 18 again.
7. Tick the box at the bottom and press **Use these numbers**. In the form, the note under the height says
   "Changed by you. Zonara read “17 ft” on page 1". Notes on the other numbers say "From your PDF".
8. Reload the page. The PDF, the numbers and your change are gone, because nothing is saved.

## Files that must be refused

| | File | What it is | What you should see |
| --- | --- | --- | --- |
| 6 | `6-empty.pdf` | 0 bytes | "This file is empty" |
| 7 | `7-fake.pdf` | A text file with a new name | "This file is not a PDF" |
| 9 | `9-password-is-test.pdf` | Locked with a password | "This PDF needs a password" |
| 10 | `10-damaged.pdf` | The second half is missing | "This PDF is damaged" |
| 17 | `17-twenty-one-pages.pdf` | One page too many | "This PDF has too many pages" |
| 18 | `18-large-without-pictures.pdf` | 5 MB on the page itself | "larger than 4 MB, even without its pictures" |

After each one, upload `1-clear.pdf`. It must work, because one bad file must not stop the next.

### Huge, empty and fake: step by step

1. Open `/plans` and upload `18-large-without-pictures.pdf`. Your browser stops it before sending. The upload
   box stays ready.
2. Upload `1-clear.pdf`. You should see 16 numbers.
3. Do the same with `6-empty.pdf` and then `7-fake.pdf`, each followed by `1-clear.pdf`.
4. Now go around the browser, as an attacker would. The API must refuse `8-huge.pdf`, because nothing made it
   smaller. In a second terminal, while the API runs:

       curl -i --data-binary @test-pdfs/8-huge.pdf http://127.0.0.1:8000/plan
       curl -i --data-binary @test-pdfs/6-empty.pdf http://127.0.0.1:8000/plan
       curl -i --data-binary @test-pdfs/7-fake.pdf http://127.0.0.1:8000/plan

   In Windows PowerShell, type `curl.exe` and put the part after `--data-binary` in quotes.

   | File | Status | Also in the reply |
   | --- | --- | --- |
   | `8-huge.pdf` | 413 | `"problem":"too_large"` |
   | `6-empty.pdf` | 422 | `"problem":"empty"` |
   | `7-fake.pdf` | 415 | `"problem":"not_a_pdf"` |

5. Look at the terminal of the API. Each PDF has one line with an outcome and a request ID. No line has the
   name of the file, a path or words from a plan.
6. Open http://127.0.0.1:8000/health. It must say `{"status":"ok"}`.

**Not safe:** a page that waits for more than a minute, a message with code or a folder name in it, an API
that stops, or numbers from the file before.
