# What the trained reader learned

Made by `python -m training.diagnose`. Do not edit it.
[docs/model-card.md](../../docs/model-card.md) explains what this means.

## Familiar and unfamiliar words

| Applications | Right result | False values |
| --- | --- | --- |
| Training, which it learned from | 99.2% (30325/30560) | 6 |
| Validation, with other words and layouts | 64.8% (1971/3040) | 26 |

## Training again without some of the words

Each field has a few wordings in the training part. Here the model learns 4 times,
each time without some wordings, and then has to place exactly those values.

| Field | Right | Wrong field | Unsure | Said not an answer |
| --- | --- | --- | --- | --- |
| **All** | 79.8% (22147/27746) | 1379 | 1903 | 2317 |
| `application_date` | 100.0% (1727/1727) | 0 | 0 | 0 |
| `lot_sqft` | 63.4% (1107/1746) | 262 | 377 | 0 |
| `main_homes` | 56.1% (974/1737) | 367 | 237 | 159 |
| `adus` | 78.9% (1381/1751) | 1 | 369 | 0 |
| `bedrooms` | 95.6% (1663/1740) | 0 | 77 | 0 |
| `cottage_sqft` | 88.0% (1520/1727) | 207 | 0 | 0 |
| `total_floor_sqft` | 85.4% (1473/1725) | 0 | 252 | 0 |
| `covered_sqft` | 86.2% (1473/1708) | 0 | 2 | 233 |
| `height_ft` | 76.4% (1327/1736) | 0 | 48 | 361 |
| `roof_rise_per_12` | 67.3% (1178/1751) | 0 | 0 | 573 |
| `front_setback_ft` | 63.5% (1112/1752) | 0 | 0 | 640 |
| `side_setback_average_ft` | 59.5% (1041/1750) | 275 | 434 | 0 |
| `side_setback_narrowest_ft` | 79.3% (1350/1703) | 2 | 0 | 351 |
| `rear_setback_ft` | 84.5% (1440/1705) | 265 | 0 | 0 |
| `rear_on_alley` | 100.0% (1748/1748) | 0 | 0 | 0 |
| `building_gap_ft` | 93.8% (1633/1740) | 0 | 107 | 0 |

## Training again with one thing taken away

Scored on validation.

| Model | Right result | False values |
| --- | --- | --- |
| The saved model | 64.8% (1971/3040) | 26 |
| No parts of words | 51.4% (1564/3040) | 100 |
| No pairs of words | 63.4% (1927/3040) | 24 |
| No words from the rest of the sentence | 63.4% (1927/3040) | 24 |
| No column titles | 50.6% (1537/3040) | 39 |
| No hiding of words while learning | 46.3% (1408/3040) | 133 |
| No words at all, only the kind of value | 25.3% (769/3040) | 0 |

## Does a higher score mean more?

Values that the model gave on validation, by its own score.

| Score | Values that are right |
| --- | --- |
| 0.5 to 0.6 | 96.7% (202/209) |
| 0.6 to 0.7 | 99.2% (131/132) |
| 0.7 to 0.8 | 94.4% (301/319) |
| 0.8 to 0.9 | 100.0% (403/403) |
| 0.9 to 1 | 100.0% (656/656) |

## Examples and strongest words

| Field | Training examples | Words that point to it most |
| --- | --- | --- |
| `application_date` | 1747 | date, submitted, filed, package, prepared, issue |
| `lot_sqft` | 1757 | site area, lot, lot area, parcel, area lot, county |
| `main_homes` | 1749 | houses, main, today, number existing, primary, units |
| `adus` | 1760 | adu, adus, new, after, count +, all |
| `bedrooms` | 1757 | no, number bedrooms, unit, beds, dadu, rooms |
| `cottage_sqft` | 1774 | new, dadu floor, unit, gross, gfa, dadu |
| `total_floor_sqft` | 1768 | +, all, gfa, all lot, house, gives |
| `covered_sqft` | 1754 | lot, total site, coverage, every, proposed area, all |
| `height_ft` | 1743 | new, average to, dadu, unit, building, height |
| `roof_rise_per_12` | 1768 | new, dadu, roof slope, new roof, slope roof, dadu roof |
| `front_setback_ft` | 1788 | lot, front, to, street, line, sits |
| `side_setback_average_ft` | 1785 | avg, out, side, mean, to dadu, to |
| `side_setback_narrowest_ft` | 1742 | min, least, side, point, along, tightest |
| `rear_setback_ft` | 1756 | rear, line, distance to, to, yard, to back |
| `rear_on_alley` | 1757 | alley, rear, does, onto, backs, property |
| `building_gap_ft` | 1750 | to dadu, two, house, from, apart, to |
| not an answer | 36512 | max, shed, deck, house, side setback, new dadu |
