# The five worst mistakes on the practice PDFs

**What "worst" means here.** The mistakes are sorted by the harm they do:

1. a wrong value that looks certain, because nobody may check it
2. a clear value called ambiguous, or something reported for a field that is not there
3. a value that is missed, where the cause that loses the most values comes first

Each cause is shown once, by one example. The two scanned PDFs are reported as failed PDFs instead.
`report.md` lists every mistake.

## 1. The height of a hedge became the height of the cottage

| | |
| --- | --- |
| PDF and field | PR-0019, `height_ft` |
| Right answer | 40 feet |
| Reader | found: 6 ft |
| Text on the page | Page 1: "How high is the hedge? 6 ft." Page 2: "How tall is the carriage house?" and below it "40 feet" |
| Why it failed | "High" is a word for height. The reader has a list of things that are not the cottage, such as a fence and a shed, and a hedge is not on it. It also missed the real height (mistake 4), so nothing disagreed with the 6 ft |
| Kind of problem | Reader limitation |
| Possible fix | Only accept a height if the words beside it name the cottage or the building, instead of listing everything it must not be |

The same hedge made three correct heights look ambiguous, in PR-0016, PR-0018 and PR-0020.

## 2. The closest side distance was offered as the average one

| | |
| --- | --- |
| PDF and field | PR-0003, `side_setback_average_ft` |
| Right answer | about 8'-0" |
| Reader | ambiguous: 6 feet, which could be the average or the narrowest |
| Text on the page | Page 1: "How far is it from the side line, taking the mean?" and below it "approx. 8'-0"". Page 2: "How near does it get to the side line? 6 feet." |
| Why it failed | The patterns know "nearest" and "closest" but not "how near". So "side line" looked like a vague label. The real average was missed (mistake 4) |
| Kind of problem | Reader limitation |
| Possible fix | Add "near" to the words for the narrowest side |

## 3. A greenhouse looked like the cottage

| | |
| --- | --- |
| PDF and field | PR-0014, `cottage_sqft` |
| Right answer | not in the document |
| Reader | ambiguous: 88 SF, which could be the cottage or the whole floor area |
| Text on the page | "Greenhouse size" and below it "88 SF" |
| Why it failed | "Size" is a vague word for an area, and "greenhouse" is one word that the reader does not know. It did not choose a value, but it pointed at the wrong building |
| Kind of problem | Reader limitation |
| Possible fix | A vague label is only allowed if it has no unknown noun in it |

## 4. An answer one step to the right of its question was not seen

| | |
| --- | --- |
| PDF and field | PR-0015, `height_ft` |
| Right answer | 32 feet |
| Reader | unsupported: the label is there, but no value could be read beside it |
| Text on the page | "How tall is the carriage house?" and below it, 14 points further right, "32 feet" |
| Why it failed | The reader looks for a label straight above a value, within 4 points. In this layout every answer is indented, so it found 6 of 132 values |
| Kind of problem | Layout, and a reader rule that is too strict |
| Possible fix | Allow a small step to the right. A trial found 101 more values. It was not kept, because the practice PDFs must stay a fair comparison |

## 5. A label with new words was not recognised

| | |
| --- | --- |
| PDF and field | PR-0018, `main_homes` |
| Right answer | 2 |
| Reader | not found |
| Text on the page | "Houses (main)" and below it "2" |
| Why it failed | The pattern expects "main houses", in that order. "Intake day" for the date and "House to carriage house" for the gap failed in the same way. Together they are 20 of the 21 values missed in the readable table PDFs |
| Kind of problem | Reader limitation |
| Possible fix | Add these words. The next unknown document will use other ones, which is the reason to try a trained model |
