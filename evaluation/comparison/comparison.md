# The two readers side by side, on validation

Made by `python -m evaluation.compare`. Do not edit it.
[docs/comparison.md](../../docs/comparison.md) explains what it means.

**This is development data, not a fair test.** The patterns were improved with it.
Both readers got the same 200 PDFs and the same answers (`51aca8b29280`).

## Results on the 190 PDFs with text

| Measure | “fixed patterns 1” | “trained model 2” |
| --- | --- | --- |
| Right result | 99.8% (3034/3040) | 64.8% (1971/3040) |
| Same words and value | 99.9% (2674/2676) | 63.2% (1692/2676) |
| Same value after changing units | 99.9% (2674/2676) | 63.3% (1693/2676) |
| Given values that are right | 100.0% (2674/2674) | 98.5% (1693/1719) |
| Missing fields recognised | 99.7% (319/320) | 79.4% (254/320) |
| Values missed | 2 | 424 |
| Wrong values | 0 | 3 |
| Values for an absent field | 0 | 22 |
| Picked one on an unclear page | 0 | 1 |
| Said ambiguous | 33 | 626 |
| Unclear fields flagged | 93.2% (41/44) | 54.5% (24/44) |
| PDFs that could not be read | 10 | 10 |

## Values found, by field

All PDFs, with the scans.

| Field | “fixed patterns 1” | “trained model 2” |
| --- | --- | --- |
| `application_date` | 94.8% (164/173) | 94.8% (164/173) |
| `lot_sqft` | 94.9% (167/176) | 25.6% (45/176) |
| `main_homes` | 95.5% (171/179) | 95.5% (171/179) |
| `adus` | 94.2% (162/172) | 94.8% (163/172) |
| `bedrooms` | 94.6% (159/168) | 45.2% (76/168) |
| `cottage_sqft` | 95.0% (170/179) | 93.8% (168/179) |
| `total_floor_sqft` | 96.0% (167/174) | 0.0% (0/174) |
| `covered_sqft` | 96.1% (172/179) | 23.5% (42/179) |
| `height_ft` | 94.9% (169/178) | 0.0% (0/178) |
| `roof_rise_per_12` | 95.5% (169/177) | 95.5% (169/177) |
| `front_setback_ft` | 97.2% (171/176) | 47.7% (84/176) |
| `side_setback_average_ft` | 95.7% (155/162) | 74.1% (120/162) |
| `side_setback_narrowest_ft` | 95.6% (174/182) | 24.7% (45/182) |
| `rear_setback_ft` | 94.3% (166/176) | 94.3% (166/176) |
| `rear_on_alley` | 94.4% (168/178) | 94.4% (168/178) |
| `building_gap_ft` | 96.0% (170/177) | 63.3% (112/177) |

## Causes of mistakes

One mistake is one field of one PDF without a right result. Scans are counted too.

| Cause | “fixed patterns 1” | “trained model 2” |
| --- | --- | --- |
| scan without text | 96.4% (159/165) | 13.0% (159/1228) |
| the page itself is unclear | 1.8% (3/165) | 1.6% (20/1228) |
| misspelled label | 0.0% (0/165) | 0.6% (7/1228) |
| label variation: a word that the training pages never had | 1.2% (2/165) | 55.9% (687/1228) |
| label variation: known words in a new phrase | 0.0% (0/165) | 6.7% (82/1228) |
| value of another field put here | 0.0% (0/165) | 13.5% (166/1228) |
| unrelated number put here | 0.0% (0/165) | 8.7% (107/1228) |
| a label with no value beside it | 0.6% (1/165) | 0.0% (0/1228) |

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

## “trained model 2”: what happens to each clear value

| Words beside the value | Right field | Wrong field | Unsure | Left out |
| --- | --- | --- | --- | --- |
| misspelled label | 30.0% (3/10) | 0 | 4 | 3 |
| label variation: a word that the training pages never had | 70.5% (1745/2474) | 178 | 452 | 99 |
| label variation: known words in a new phrase | 74.2% (236/318) | 44 | 38 | 0 |

The phrases that cost the most:

| Words | Belongs to | The reader said | Not in training | Times |
| --- | --- | --- | --- | --- |
| between backyard home street boundary there | `front_setback_ft` | unsure: front_setback_ft | home, boundary, there | 97 |
| land own covers | `lot_sqft` | covered_sqft | land, own | 95 |
| top backyard home above ground | `height_ft` | unsure: rear_setback_ft | home, above, ground | 90 |
| closest corner comes within side boundary | `side_setback_narrowest_ft` | unsure: side_setback_average_ft side_setback_narrowest_ft | closest, corner, within, boundary | 89 |
| taking every building every floor reach | `total_floor_sqft` | covered_sqft | taking | 82 |
| main residence to backyard home | `building_gap_ft` | left out | home | 58 |
| all floors all buildings | `total_floor_sqft` | unsure: total_floor_sqft covered_sqft | floors | 49 |
| side boundary nearest | `side_setback_narrowest_ft` | unsure: side_setback_average_ft side_setback_narrowest_ft | boundary, nearest | 45 |
| backyard home top roof | `height_ft` | unsure: rear_setback_ft | home | 44 |
| roofed area lot | `covered_sqft` | lot_sqft | – | 44 |
| height backyard home | `height_ft` | left out | home | 41 |
| floor space every building | `total_floor_sqft` | unsure: covered_sqft | – | 38 |
| side boundary typical distance | `side_setback_average_ft` | unsure: side_setback_average_ft side_setback_narrowest_ft | boundary, typical | 36 |
| taking every buidling every floor reach | `total_floor_sqft` | unsure: total_floor_sqft covered_sqft | taking | 2 |
| bacykard home floor space | `cottage_sqft` | unsure: cottage_sqft total_floor_sqft | bacykard, home | 1 |

One example of each cause:

| Cause | PDF | Field | Result | Right answer | Reader |
| --- | --- | --- | --- | --- | --- |
| scan without text | VA-0001 | `cottage_sqft` | false alarm | not in the document | unsupported: This PDF has no text inside. It may be a scan. |
| the page itself is unclear | VA-0002 | `lot_sqft` | chose anyway | there, but unreadable | found: 1711.0 from “1,711 ft²” |
| misspelled label | VA-0033 | `total_floor_sqft` | called ambiguous | 2668.0 from “2668 sf” | ambiguous: ambiguous: “2668 sf” |
| label variation: a word that the training pages never had | VA-0196 | `lot_sqft` | wrong value | 6708.24 from “0.154 ac” | found: 1746.0 from “1,746 SF” |
| label variation: known words in a new phrase | VA-0014 | `covered_sqft` | wrong value | 1616.0 from “1,616 ft²” | found: 2760.0 from “2760 sf” |
| value of another field put here | VA-0020 | `lot_sqft` | false value | not in the document | found: 1438.0 from “1438 square feet” |
| unrelated number put here | VA-0005 | `bedrooms` | false value | not in the document | found: 2 from “2” |
