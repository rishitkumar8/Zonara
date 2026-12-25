# What the trained reader learned

Made by `python -m training.diagnose`. Do not edit it.
[docs/model-card.md](../../docs/model-card.md) explains what this means.

## Familiar and unfamiliar words

| Applications | Right result | False values |
| --- | --- | --- |
| Training, which it learned from | 99.6% (30421/30560) | 1 |
| Validation, with other words and layouts | 57.0% (1732/3040) | 20 |

## Training again without some of the words

Each field has a few wordings in the training part. Here the model learns 4 times,
each time without some wordings, and then has to place exactly those values.

| Field | Right | Wrong field | Unsure | Said not an answer |
| --- | --- | --- | --- | --- |
| **All** | 78.0% (21637/27746) | 2043 | 1896 | 2170 |
| `application_date` | 100.0% (1727/1727) | 0 | 0 | 0 |
| `lot_sqft` | 63.4% (1107/1746) | 428 | 211 | 0 |
| `main_homes` | 37.9% (658/1737) | 322 | 158 | 599 |
| `adus` | 86.1% (1507/1751) | 161 | 83 | 0 |
| `bedrooms` | 95.6% (1663/1740) | 0 | 77 | 0 |
| `cottage_sqft` | 62.3% (1075/1727) | 207 | 445 | 0 |
| `total_floor_sqft` | 100.0% (1725/1725) | 0 | 0 | 0 |
| `covered_sqft` | 86.2% (1473/1708) | 0 | 2 | 233 |
| `height_ft` | 79.2% (1375/1736) | 361 | 0 | 0 |
| `roof_rise_per_12` | 95.6% (1674/1751) | 0 | 0 | 77 |
| `front_setback_ft` | 55.2% (968/1752) | 234 | 376 | 174 |
| `side_setback_average_ft` | 65.5% (1146/1750) | 64 | 540 | 0 |
| `side_setback_narrowest_ft` | 79.3% (1351/1703) | 2 | 0 | 350 |
| `rear_setback_ft` | 84.5% (1441/1705) | 264 | 0 | 0 |
| `rear_on_alley` | 100.0% (1748/1748) | 0 | 0 | 0 |
| `building_gap_ft` | 57.4% (999/1740) | 0 | 4 | 737 |

## Training again with one thing taken away

Scored on validation.

| Model | Right result | False values |
| --- | --- | --- |
| The saved model | 57.0% (1732/3040) | 20 |
| No parts of words | 37.0% (1124/3040) | 182 |
| No pairs of words | 58.8% (1786/3040) | 19 |
| No words from the rest of the sentence | 56.8% (1728/3040) | 20 |
| No column titles | 50.6% (1538/3040) | 137 |
| No hiding of words while learning | 38.6% (1175/3040) | 117 |
| No words at all, only the kind of value | 27.0% (821/3040) | 0 |

## Does a higher score mean more?

Values that the model gave on validation, by its own score.

| Score | Values that are right |
| --- | --- |
| 0.5 to 0.6 | 94.2% (98/104) |
| 0.6 to 0.7 | 99.4% (345/347) |
| 0.7 to 0.8 | 96.2% (255/265) |
| 0.8 to 0.9 | 100.0% (402/402) |
| 0.9 to 1 | 99.4% (358/360) |

## Examples and strongest words

| Field | Training examples | Words that point to it most |
| --- | --- | --- |
| `application_date` | 1747 | submitted, filed, date, issue, prepared, issue date |
| `lot_sqft` | 1757 | lot, lot area, total lot, parcel, site area, show |
| `main_homes` | 1749 | houses, number, primary, site, main, units |
| `adus` | 1760 | adu, +, adus, to, new, adu new |
| `bedrooms` | 1757 | no, beds, new, unit, dadu, planned |
| `cottage_sqft` | 1774 | new, gfa, unit, dadu floor, itself, gross |
| `total_floor_sqft` | 1768 | gfa, house, total gfa, floor, combined, gfa site |
| `covered_sqft` | 1754 | all, lot, sheds, proposed area, every, coverage |
| `height_ft` | 1743 | new, max, height, stand, grade, overall |
| `roof_rise_per_12` | 1768 | new, roof slope, dadu, new roof, dadu roof, pitch |
| `front_setback_ft` | 1788 | front, back side, street, new unit, to new, from property |
| `side_setback_average_ft` | 1785 | avg, side, mean, works, out, setback |
| `side_setback_narrowest_ft` | 1742 | min, least, setback dadu, side, yard, min side |
| `rear_setback_ft` | 1756 | rear, back, to, remains, behind, line |
| `rear_on_alley` | 1757 | alley, rear, lot, onto, property, backs |
| `building_gap_ft` | 1750 | to, house, to dadu, between, separation, apart |
| not an answer | 36512 | shed, side setback, deck, new dadu, fence, house |
