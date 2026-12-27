# Test the upload by hand

Make the files first. Everything in them is made up:

    python scripts/make_test_pdfs.py test-pdfs

Start the API and the website as the [README](../README.md#run-it) describes, and open
http://localhost:3000/plans. Do it once on a computer and once in a narrow window or on a phone.

## Five PDFs: check and correct

| | File | What you should see |
| --- | --- | --- |
| 1 | `1-clear.pdf` | 16 numbers, all "Found". Cottage height says 18.5 ft, "Page 1: DADU height: 18'-6"", and a picture with a red frame around 18'-6" |
| 2 | `2-two-values.pdf` | "To the rear lot line" is "Not clear": it shows 5 ft and 7 ft, and Zonara does not choose. The floor area is a range. "Front" says "About 58 ft" |
| 3 | `3-wrong-height.pdf` | **A wrong number.** Cottage height says 30 ft. The words beside it are about the property next door |
| 4 | `4-other-words.pdf` | "No numbers found in this PDF". The numbers are there, in words that Zonara does not know. It leaves them empty and does not guess |
| 5 | `5-scan.pdf` | A message that the PDF has no text and may be a scan |

### Correct the wrong number

Use `3-wrong-height.pdf`.

1. Find "Cottage height". Read the words and look at the picture. They show why 30 ft is wrong.
2. Open the PDF and find the new cottage's own height: "Top of the little house", 17 ft.
3. Press **Change**, type `tall` and press **Save**. You should see an error, and 30 ft should not change.
4. Type `17`, keep the unit on ft, and press **Save**.
5. Check three things. The large number is 17 ft. The label says **Changed by you**. Below it is still
   **Zonara read: 30 ft**, with the same words and picture. That is how you tell its answer from yours.
6. Press **Undo my change**. 30 ft and "Found" come back. Then change it to 17 again.
7. Tick the box at the bottom and press **Use these numbers**. In the form, the note under the height says
   "Changed by you. Zonara read “30 ft” on page 1". Notes on the other numbers say "From your PDF".
8. Reload the page. The PDF, the numbers and your change are gone, because nothing is saved.

## Files that must be refused

| | File | What it is | What you should see |
| --- | --- | --- | --- |
| 6 | `6-empty.pdf` | 0 bytes | "This file is empty" |
| 7 | `7-fake.pdf` | A text file with a new name | "This file is not a PDF" |
| 8 | `8-huge.pdf` | About 31 MB | "This file is larger than 4 MB" |
| 9 | `9-password-is-test.pdf` | Locked with a password | "This PDF needs a password" |
| 10 | `10-damaged.pdf` | The second half is missing | "This PDF is damaged" |
| 11 | `11-eleven-pages.pdf` | One page too many | "This PDF has too many pages" |

After each one, upload `1-clear.pdf`. It must work, because one bad file must not stop the next.
