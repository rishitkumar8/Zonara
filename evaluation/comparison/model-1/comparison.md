# The two readers side by side, on validation

Made by `python -m evaluation.compare`. Do not edit it.
[docs/comparison.md](../../docs/comparison.md) explains what it means.

**This is development data, not a fair test.** The patterns were improved with it.
Both readers got the same 200 PDFs and the same answers (`51aca8b29280`).

## Results on the 190 PDFs with text

| Measure | “fixed patterns 1” | “trained model 1” |
| --- | --- | --- |
| Right result | 99.8% (3034/3040) | 57.0% (1732/3040) |
| Same words and value | 99.9% (2674/2676) | 54.5% (1458/2676) |
| Same value after changing units | 99.9% (2674/2676) | 54.5% (1458/2676) |
| Given values that are right | 100.0% (2674/2674) | 98.7% (1458/1478) |
| Missing fields recognised | 99.7% (319/320) | 78.8% (252/320) |
| Values missed | 2 | 651 |
| Wrong values | 0 | 0 |
| Values for an absent field | 0 | 16 |
| Picked one on an unclear page | 0 | 4 |
| Said ambiguous | 33 | 642 |
| Unclear fields flagged | 93.2% (41/44) | 50.0% (22/44) |
| PDFs that could not be read | 10 | 10 |

## Values found, by field

All PDFs, with the scans.

| Field | “fixed patterns 1” | “trained model 1” |
| --- | --- | --- |
| `application_date` | 94.8% (164/173) | 94.8% (164/173) |
| `lot_sqft` | 94.9% (167/176) | 19.9% (35/176) |
| `main_homes` | 95.5% (171/179) | 72.1% (129/179) |
| `adus` | 94.2% (162/172) | 47.1% (81/172) |
| `bedrooms` | 94.6% (159/168) | 0.0% (0/168) |
| `cottage_sqft` | 95.0% (170/179) | 94.4% (169/179) |
| `total_floor_sqft` | 96.0% (167/174) | 0.0% (0/174) |
| `covered_sqft` | 96.1% (172/179) | 5.0% (9/179) |
| `height_ft` | 94.9% (169/178) | 0.0% (0/178) |
| `roof_rise_per_12` | 95.5% (169/177) | 95.5% (169/177) |
| `front_setback_ft` | 97.2% (171/176) | 76.1% (134/176) |
| `side_setback_average_ft` | 95.7% (155/162) | 74.1% (120/162) |
| `side_setback_narrowest_ft` | 95.6% (174/182) | 0.0% (0/182) |
| `rear_setback_ft` | 94.3% (166/176) | 94.3% (166/176) |
| `rear_on_alley` | 94.4% (168/178) | 94.4% (168/178) |
| `building_gap_ft` | 96.0% (170/177) | 64.4% (114/177) |

## Causes of mistakes

One mistake is one field of one PDF without a right result. Scans are counted too.

| Cause | “fixed patterns 1” | “trained model 1” |
| --- | --- | --- |
| scan without text | 96.4% (159/165) | 10.8% (159/1467) |
| the page itself is unclear | 1.8% (3/165) | 1.5% (22/1467) |
| misspelled label | 0.0% (0/165) | 0.4% (6/1467) |
| label variation: a word that the training pages never had | 1.2% (2/165) | 66.1% (970/1467) |
| label variation: known words in a new phrase | 0.0% (0/165) | 2.6% (38/1467) |
| value of another field put here | 0.0% (0/165) | 18.5% (272/1467) |
| a label with no value beside it | 0.6% (1/165) | 0.0% (0/1467) |

## “fixed patterns 1”: what happens to each clear value

| Words beside the value | Right field | Wrong field | Unsure | Left out |
| --- | --- | --- | --- | --- |
| misspelled label | 100.0% (10/10) | 0 | 0 | 0 |
| label variation: a word that the training pages never had | 99.9% (2472/2474) | 0 | 0 | 2 |
| label variation: known words in a new phrase | 100.0% (318/318) | 0 | 0 | 0 |

The phrases that cost the most:

| Words | Belongs to | The reader said | Not in training | Times |
| --- | --- | --- | --- | --- |
| land area accessory dwellings total | `adus` | left out | land, dwellings | 1 |
| slepeing rooms backyard home | `bedrooms` | left out | slepeing, rooms, home | 1 |

One example of each cause:

| Cause | PDF | Field | Result | Right answer | Reader |
| --- | --- | --- | --- | --- | --- |
| scan without text | VA-0001 | `cottage_sqft` | false alarm | not in the document | unsupported: This PDF has no text inside. It may be a scan. |
| the page itself is unclear | VA-0068 | `bedrooms` | unclear not noticed | there, but unreadable | not found: not in the document |
| label variation: a word that the training pages never had | VA-0167 | `bedrooms` | missed | 2 from “2” | not found: not in the document |
| a label with no value beside it | VA-0034 | `rear_setback_ft` | false alarm | not in the document | unsupported: The label is there, but no value could be read beside it: Back boundary meets an alley .................................................................................................... |

## “trained model 1”: what happens to each clear value

| Words beside the value | Right field | Wrong field | Unsure | Left out |
| --- | --- | --- | --- | --- |
| misspelled label | 40.0% (4/10) | 1 | 4 | 1 |
| label variation: a word that the training pages never had | 58.8% (1454/2474) | 314 | 485 | 221 |
| label variation: known words in a new phrase | 88.0% (280/318) | 38 | 0 | 0 |

The phrases that cost the most:

| Words | Belongs to | The reader said | Not in training | Times |
| --- | --- | --- | --- | --- |
| sleeping rooms backyard home | `bedrooms` | left out | sleeping, rooms, home | 122 |
| land own covers | `lot_sqft` | covered_sqft | land, own | 95 |
| top backyard home above ground | `height_ft` | unsure: front_setback_ft rear_setback_ft | home, above, ground | 90 |
| closest corner comes within side boundary | `side_setback_narrowest_ft` | unsure: side_setback_average_ft side_setback_narrowest_ft | closest, corner, within, boundary | 89 |
| counting one accessory dwellings number | `adus` | main_homes | counting, dwellings | 88 |
| taking every building every floor reach | `total_floor_sqft` | covered_sqft | taking | 82 |
| main residence to backyard home | `building_gap_ft` | left out | home | 58 |
| all floors all buildings | `total_floor_sqft` | covered_sqft | floors | 49 |
| land area | `lot_sqft` | unsure: lot_sqft cottage_sqft | land | 48 |
| side boundary closest point | `side_setback_narrowest_ft` | unsure: side_setback_average_ft side_setback_narrowest_ft | boundary, closest | 45 |
| side boundary nearest | `side_setback_narrowest_ft` | unsure: side_setback_average_ft side_setback_narrowest_ft | boundary, nearest | 45 |
| backyard home bedrooms | `bedrooms` | unsure: bedrooms | home | 44 |
| backyard home top roof | `height_ft` | unsure: rear_setback_ft | home | 44 |
| height backyard home | `height_ft` | unsure: height_ft | home | 41 |
| clear front boundary | `front_setback_ft` | left out | clear, boundary | 40 |

One example of each cause:

| Cause | PDF | Field | Result | Right answer | Reader |
| --- | --- | --- | --- | --- | --- |
| scan without text | VA-0001 | `cottage_sqft` | false alarm | not in the document | unsupported: This PDF has no text inside. It may be a scan. |
| the page itself is unclear | VA-0014 | `lot_sqft` | chose anyway | conflicting: “2,752 ft²” and “2760 sf” | found: 2752.0 from “2,752 ft²” |
| misspelled label | VA-0033 | `total_floor_sqft` | called ambiguous | 2668.0 from “2668 sf” | ambiguous: ambiguous: “2668 sf” |
| label variation: a word that the training pages never had | VA-0002 | `side_setback_narrowest_ft` | called ambiguous | 3.0 from “3'-0"” | ambiguous: ambiguous: “3'-0"” |
| label variation: known words in a new phrase | VA-0004 | `total_floor_sqft` | missed | 1430.0 from “1,430 square feet” | not found: not in the document |
| value of another field put here | VA-0015 | `main_homes` | false value | not in the document | found: 2 from “2” |
