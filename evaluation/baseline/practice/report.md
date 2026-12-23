# Score of “fixed patterns 1” on practice

Made by `python -m evaluation.score`. Do not edit it.
[docs/baseline.md](../../../docs/baseline.md) explains every number.

The unit is one field of one document. All documents are made up.

| Measure | All 20 PDFs | Without failed PDFs |
| --- | --- | --- |
| Right result, all fields | 44.7% (143/320) | 49.6% (143/288) |
| Same words and value | 37.6% (99/263) | 42.5% (99/233) |
| Same value after changing units | 37.6% (99/263) | 42.5% (99/233) |
| Precision | 99.0% (99/100) | 99.0% (99/100) |
| Recall | 37.6% (99/263) | 42.5% (99/233) |
| Missing fields recognised | 85.4% (35/41) | 89.7% (35/39) |
| False values | 0.0% (0/41) | 0.0% (0/39) |
| Unclear fields flagged | 56.2% (9/16) | 56.2% (9/16) |
| F1 | 0.545 | 0.595 |
| Said ambiguous | 12 | 12 |

Special cases right: 65.0% (13/20).

Failed PDFs: 2.
- PR-0008: This PDF has no text inside. It may be a scan.
- PR-0017: This PDF has no text inside. It may be a scan.

## By field

| Field | Right result | Same words | Same value | Precision | F1 | Mistakes |
| --- | --- | --- | --- | --- | --- | --- |
| `application_date` | 35.0% (7/20) | 7.1% (1/14) | 7.1% (1/14) | 100.0% (1/1) | 0.133 | 13 missed |
| `lot_sqft` | 45.0% (9/20) | 45.0% (9/20) | 45.0% (9/20) | 100.0% (9/9) | 0.621 | 11 missed |
| `main_homes` | 25.0% (5/20) | 6.2% (1/16) | 6.2% (1/16) | 100.0% (1/1) | 0.118 | 15 missed |
| `adus` | 45.0% (9/20) | 41.2% (7/17) | 41.2% (7/17) | 100.0% (7/7) | 0.583 | 10 missed, 1 unclear not noticed |
| `bedrooms` | 55.0% (11/20) | 52.6% (10/19) | 52.6% (10/19) | 100.0% (10/10) | 0.690 | 9 missed |
| `cottage_sqft` | 40.0% (8/20) | 33.3% (4/12) | 33.3% (4/12) | 100.0% (4/4) | 0.500 | 8 missed, 2 false alarm, 2 unclear not noticed |
| `total_floor_sqft` | 45.0% (9/20) | 43.8% (7/16) | 43.8% (7/16) | 100.0% (7/7) | 0.609 | 9 missed, 2 false alarm |
| `covered_sqft` | 45.0% (9/20) | 50.0% (9/18) | 50.0% (9/18) | 100.0% (9/9) | 0.667 | 9 missed, 2 unclear not noticed |
| `height_ft` | 30.0% (6/20) | 27.8% (5/18) | 27.8% (5/18) | 83.3% (5/6) | 0.417 | 1 wrong value, 9 missed, 3 called ambiguous, 1 false alarm |
| `roof_rise_per_12` | 50.0% (10/20) | 47.4% (9/19) | 47.4% (9/19) | 100.0% (9/9) | 0.643 | 10 missed |
| `front_setback_ft` | 50.0% (10/20) | 47.1% (8/17) | 47.1% (8/17) | 100.0% (8/8) | 0.640 | 9 missed, 1 unclear not noticed |
| `side_setback_average_ft` | 40.0% (8/20) | 35.3% (6/17) | 35.3% (6/17) | 100.0% (6/6) | 0.522 | 10 missed, 1 called ambiguous, 1 unclear not noticed |
| `side_setback_narrowest_ft` | 55.0% (11/20) | 50.0% (8/16) | 50.0% (8/16) | 100.0% (8/8) | 0.667 | 8 missed, 1 false alarm |
| `rear_setback_ft` | 55.0% (11/20) | 43.8% (7/16) | 43.8% (7/16) | 100.0% (7/7) | 0.609 | 9 missed |
| `rear_on_alley` | 70.0% (14/20) | 50.0% (6/12) | 50.0% (6/12) | 100.0% (6/6) | 0.667 | 6 missed |
| `building_gap_ft` | 30.0% (6/20) | 12.5% (2/16) | 12.5% (2/16) | 100.0% (2/2) | 0.222 | 14 missed |

## By document

| PDF | Layout | Harder because of | Right result | Same value | Mistakes |
| --- | --- | --- | --- | --- | --- |
| PR-0001 | interview | missing fields, repeated values, approximate value, ambiguous label, competing numbers | 25.0% (4/16) | 16.7% (2/12) | 10 missed, 2 unclear not noticed |
| PR-0002 | matrix | missing fields, repeated values, range, competing numbers | 93.8% (15/16) | 93.3% (14/15) | 1 missed |
| PR-0003 | interview | missing fields, repeated values, approximate value, conflicting values, competing numbers | 25.0% (4/16) | 8.3% (1/12) | 10 missed, 1 called ambiguous, 1 false alarm |
| PR-0004 | matrix | missing fields, ambiguous label | 68.8% (11/16) | 76.9% (10/13) | 3 missed, 2 unclear not noticed |
| PR-0005 | interview | missing fields, illegible value, competing numbers | 25.0% (4/16) | 0.0% (0/12) | 12 missed |
| PR-0006 | matrix | missing fields, repeated values, ambiguous label, illegible value, misspelled label, competing numbers | 75.0% (12/16) | 66.7% (8/12) | 4 missed |
| PR-0007 | interview | missing fields, misspelled label, competing numbers | 12.5% (2/16) | 0.0% (0/14) | 14 missed |
| PR-0008 | matrix | missing fields, repeated values, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/14) | 14 missed, 2 false alarm |
| PR-0009 | interview | missing fields, repeated values, range | 25.0% (4/16) | 20.0% (3/15) | 12 missed |
| PR-0010 | matrix | missing fields, repeated values, approximate value | 81.2% (13/16) | 80.0% (12/15) | 3 missed |
| PR-0011 | interview | missing fields, approximate value, range, illegible value, competing numbers | 25.0% (4/16) | 0.0% (0/12) | 12 missed |
| PR-0012 | matrix | missing fields, range, conflicting values, competing numbers | 87.5% (14/16) | 84.6% (11/13) | 2 missed |
| PR-0013 | interview | missing fields, ambiguous label, competing numbers | 12.5% (2/16) | 0.0% (0/12) | 12 missed, 2 unclear not noticed |
| PR-0014 | matrix | missing fields, illegible value, misspelled label, competing numbers | 68.8% (11/16) | 80.0% (8/10) | 2 missed, 2 false alarm, 1 unclear not noticed |
| PR-0015 | interview | misspelled label, competing numbers | 0.0% (0/16) | 0.0% (0/16) | 16 missed |
| PR-0016 | matrix | missing fields, competing numbers | 75.0% (12/16) | 76.9% (10/13) | 2 missed, 1 called ambiguous, 1 false alarm |
| PR-0017 | interview | scanned page | 0.0% (0/16) | 0.0% (0/16) | 16 missed |
| PR-0018 | matrix | missing fields, repeated values, illegible value, misspelled label | 81.2% (13/16) | 78.6% (11/14) | 2 missed, 1 called ambiguous |
| PR-0019 | interview | missing fields, approximate value, competing numbers | 31.2% (5/16) | 0.0% (0/11) | 1 wrong value, 10 missed |
| PR-0020 | matrix | missing fields, range, conflicting values, competing numbers | 81.2% (13/16) | 75.0% (9/12) | 2 missed, 1 called ambiguous |

## Every mistake, worst first

Fields of a failed PDF are left out here.

| PDF | Field | Result | Right answer | Reader | Evidence |
| --- | --- | --- | --- | --- | --- |
| PR-0019 | `height_ft` | wrong value | 40.0 from “40 feet” | found: 6.0 from “6 ft” | p. 1: How high is the hedge? 6 ft. |
| PR-0003 | `side_setback_average_ft` | called ambiguous | 8.0 from “approx. 8'-0"” | ambiguous: ambiguous: “6 feet” | p. 2: How near does it get to the side line? 6 feet. |
| PR-0016 | `height_ft` | called ambiguous | 40.0 from “40'-0"” | ambiguous: conflicting: “40'-0"” and “5 ft” | p. 1: Carriage house height \| 40'-0" / p. 1: How high is the hedge? 5 ft. |
| PR-0018 | `height_ft` | called ambiguous | 28.0 from “28.0 ft” | ambiguous: conflicting: “3 ft” and “28.0 ft” | p. 1: How high is the hedge? 3 ft. / p. 2: Carriage house height \| 28.0 ft |
| PR-0020 | `height_ft` | called ambiguous | 15.0 to 20.0 from “15 to 20 ft” | ambiguous: conflicting: “15 to 20 ft” and “7 ft” | p. 2: Carriage house height \| 15 to 20 ft / p. 2: How high is the hedge? 7 ft. |
| PR-0003 | `height_ft` | false alarm | not in the document | unsupported: The label is there, but no value could be read beside it: How high is the hedge? | – |
| PR-0014 | `cottage_sqft` | false alarm | not in the document | ambiguous: ambiguous: “88 SF” | p. 1: Greenhouse size \| 88 SF |
| PR-0014 | `total_floor_sqft` | false alarm | not in the document | ambiguous: ambiguous: “88 SF” | p. 1: Greenhouse size \| 88 SF |
| PR-0016 | `total_floor_sqft` | false alarm | not in the document | ambiguous: ambiguous: “150 sq ft” | p. 1: Greenhouse size \| 150 sq ft |
| PR-0001 | `application_date` | missed | 2026-08-02 from “Aug 2, 2026” | not found: not in the document | – |
| PR-0001 | `lot_sqft` | missed | 5750.0 from “5,750 sq. ft.” | not found: not in the document | – |
| PR-0001 | `main_homes` | missed | 1 from “1” | unsupported: The label is there, but no value could be read beside it: How many main houses are there? | – |
| PR-0001 | `adus` | missed | 1 from “1” | not found: not in the document | – |
| PR-0001 | `total_floor_sqft` | missed | 3786.0 from “3,786 square feet” | unsupported: The label is there, but no value could be read beside it: What is the floor area of everything on the lot? | – |
| PR-0001 | `height_ft` | missed | 35.5 from “35.5 feet” | unsupported: The label is there, but no value could be read beside it: How tall is the carriage house? | – |
| PR-0001 | `roof_rise_per_12` | missed | 5.0 from “5 in 12” | unsupported: The label is there, but no value could be read beside it: What is the pitch of its roof? | – |
| PR-0001 | `side_setback_average_ft` | missed | 9.0 from “9'-0"” | unsupported: The label is there, but no value could be read beside it: How far is it from the side line, taking the mean? | – |
| PR-0001 | `side_setback_narrowest_ft` | missed | 8.5 from “8.5 feet” | not found: not in the document | – |
| PR-0001 | `rear_setback_ft` | missed | 17.5 from “~17 ft 6 in” | unsupported: The label is there, but no value could be read beside it: How far is it from the rear line? | – |
| PR-0002 | `building_gap_ft` | missed | 11.0 from “11'-0"” | not found: not in the document | – |
| PR-0003 | `lot_sqft` | missed | 11625.0 from “11625 ft²” | not found: not in the document | – |
| PR-0003 | `adus` | missed | 1 from “1” | not found: not in the document | – |
| PR-0003 | `bedrooms` | missed | 0 from “0” | unsupported: The label is there, but no value could be read beside it: How many bedrooms will the carriage house have? | – |
| PR-0003 | `cottage_sqft` | missed | 414.0 from “414 sf” | unsupported: The label is there, but no value could be read beside it: How much floor area is in the carriage house? | – |
| PR-0003 | `total_floor_sqft` | missed | 3678.0 from “3,678 sq. ft.” | unsupported: The label is there, but no value could be read beside it: What is the floor area of everything on the lot? | – |
| PR-0003 | `covered_sqft` | missed | 2397.0 from “2397 sf” | unsupported: The label is there, but no value could be read beside it: How much of the lot do buildings cover? | – |
| PR-0003 | `front_setback_ft` | missed | 81.5 from “81.5'” | unsupported: The label is there, but no value could be read beside it: How far is it from the front line? | – |
| PR-0003 | `rear_setback_ft` | missed | 24.0 from “24 ft” | unsupported: The label is there, but no value could be read beside it: How far is it from the rear line? | – |
| PR-0003 | `rear_on_alley` | missed | True from “Y” | unsupported: The label is there, but no value could be read beside it: Does an alley touch the rear line? | – |
| PR-0003 | `building_gap_ft` | missed | 21.0 from “21 feet” | unsupported: The label is there, but no value could be read beside it: How much room is there between house and carriage house? | – |
| PR-0004 | `application_date` | missed | 2027-08-14 from “2027-08-14” | not found: not in the document | – |
| PR-0004 | `main_homes` | missed | 1 from “1” | not found: not in the document | – |
| PR-0004 | `building_gap_ft` | missed | 10.0 from “10 feet” | not found: not in the document | – |
| PR-0005 | `lot_sqft` | missed | 9300.0 from “9,300 square feet” | not found: not in the document | – |
| PR-0005 | `main_homes` | missed | 2 from “2” | unsupported: The label is there, but no value could be read beside it: How many main houses are there? | – |
| PR-0005 | `adus` | missed | 1 from “1” | not found: not in the document | – |
| PR-0005 | `cottage_sqft` | missed | 638.0 from “638 SF” | unsupported: The label is there, but no value could be read beside it: How much floor area is in the carriage house? | – |
| PR-0005 | `total_floor_sqft` | missed | 3088.0 from “3,088 ft²” | unsupported: The label is there, but no value could be read beside it: What is the floor area of everything on the lot? | – |
| PR-0005 | `covered_sqft` | missed | 2009.0 from “2009 ft²” | unsupported: The label is there, but no value could be read beside it: How much of the lot do buildings cover? | – |
| PR-0005 | `height_ft` | missed | 21.0 from “252 in” | unsupported: The label is there, but no value could be read beside it: How high is the hedge? | – |
| PR-0005 | `roof_rise_per_12` | missed | 0.0 from “0/12” | unsupported: The label is there, but no value could be read beside it: What is the pitch of its roof? | – |
| PR-0005 | `side_setback_average_ft` | missed | 9.0 from “9 ft” | unsupported: The label is there, but no value could be read beside it: How far is it from the side line, taking the mean? | – |
| PR-0005 | `side_setback_narrowest_ft` | missed | 8.0 from “8 ft” | not found: not in the document | – |
| PR-0005 | `rear_on_alley` | missed | True from “Y” | unsupported: The label is there, but no value could be read beside it: Does an alley touch the rear line? | – |
| PR-0005 | `building_gap_ft` | missed | 9.5 from “9 ft 6 in” | unsupported: The label is there, but no value could be read beside it: How much room is there between house and carriage house? | – |
| PR-0006 | `application_date` | missed | 2027-05-17 from “2027-05-17” | not found: not in the document | – |
| PR-0006 | `main_homes` | missed | 1 from “1” | not found: not in the document | – |
| PR-0006 | `roof_rise_per_12` | missed | 10.0 from “10 in 12” | not found: not in the document | – |
| PR-0006 | `building_gap_ft` | missed | 20.0 from “20 ft” | not found: not in the document | – |
| PR-0007 | `lot_sqft` | missed | 2820.0 from “2,820 sq. ft.” | not found: not in the document | – |
| PR-0007 | `adus` | missed | 1 from “1” | not found: not in the document | – |
| PR-0007 | `bedrooms` | missed | 1 from “1” | unsupported: The label is there, but no value could be read beside it: How many bedrooms will the carriage house have? | – |
| PR-0007 | `cottage_sqft` | missed | 1152.0 from “1,152 sq. ft.” | unsupported: The label is there, but no value could be read beside it: How much floor area is in the carriage house? | – |
| PR-0007 | `total_floor_sqft` | missed | 3336.0 from “3,336 sf” | unsupported: The label is there, but no value could be read beside it: What is the floor area of everything on the lot? | – |
| PR-0007 | `covered_sqft` | missed | 1786.0 from “1,786 sf” | unsupported: The label is there, but no value could be read beside it: How much of the lot do biuldings cover? | – |
| PR-0007 | `height_ft` | missed | 21.0 from “252 in” | unsupported: The label is there, but no value could be read beside it: How tall is the carriage house? | – |
| PR-0007 | `roof_rise_per_12` | missed | 0.0 from “0 in 12” | unsupported: The label is there, but no value could be read beside it: What is the pitch of its roof? | – |
| PR-0007 | `front_setback_ft` | missed | 34.0 from “34.0 ft” | unsupported: The label is there, but no value could be read beside it: How far is it from the front line? | – |
| PR-0007 | `side_setback_average_ft` | missed | 6.5 from “6.5 ft” | unsupported: The label is there, but no value could be read beside it: How far is it from the side line, taking the mean? | – |
| PR-0007 | `side_setback_narrowest_ft` | missed | 5.5 from “5 ft 6 in” | not found: not in the document | – |
| PR-0007 | `rear_setback_ft` | missed | 5.5 from “5'-6"” | unsupported: The label is there, but no value could be read beside it: How far is it from the rear line? | – |
| PR-0007 | `rear_on_alley` | missed | False from “N” | unsupported: The label is there, but no value could be read beside it: Does an alley touch the rear line? | – |
| PR-0007 | `building_gap_ft` | missed | 5.0 from “5'-0"” | unsupported: The label is there, but no value could be read beside it: How much room is there between house and carriage house? | – |
| PR-0009 | `application_date` | missed | 2026-02-06 from “2/6/2026” | not found: not in the document | – |
| PR-0009 | `lot_sqft` | missed | 9888.12 from “0.227 ac” | not found: not in the document | – |
| PR-0009 | `adus` | missed | 1 from “1” | not found: not in the document | – |
| PR-0009 | `bedrooms` | missed | 2 from “2” | unsupported: The label is there, but no value could be read beside it: How many bedrooms will the carriage house have? | – |
| PR-0009 | `cottage_sqft` | missed | 361.0 from “361 sq. ft.” | unsupported: The label is there, but no value could be read beside it: How much floor area is in the carriage house? | – |
| PR-0009 | `covered_sqft` | missed | 1727.0 from “1,727 ft²” | unsupported: The label is there, but no value could be read beside it: How much of the lot do buildings cover? | – |
| PR-0009 | `height_ft` | missed | 38.5 from “38.5 feet” | unsupported: The label is there, but no value could be read beside it: How tall is the carriage house? | – |
| PR-0009 | `roof_rise_per_12` | missed | 3.0 from “3 in 12” | unsupported: The label is there, but no value could be read beside it: What is the pitch of its roof? | – |
| PR-0009 | `front_setback_ft` | missed | 54.0 from “54'” | unsupported: The label is there, but no value could be read beside it: How far is it from the front line? | – |
| PR-0009 | `side_setback_average_ft` | missed | 0.5 from “0 ft 6 in” | unsupported: The label is there, but no value could be read beside it: How far is it from the side line, taking the mean? | – |
| PR-0009 | `side_setback_narrowest_ft` | missed | 0.0 to 2.0 from “0' to 2'” | not found: not in the document | – |
| PR-0009 | `building_gap_ft` | missed | 5.0 from “5 feet” | unsupported: The label is there, but no value could be read beside it: How much room is there between house and carriage house? | – |
| PR-0010 | `application_date` | missed | 2026-10-19 from “2026-10-19” | not found: not in the document | – |
| PR-0010 | `main_homes` | missed | 1 from “1” | not found: not in the document | – |
| PR-0010 | `building_gap_ft` | missed | 2.0 from “2 feet ±” | not found: not in the document | – |
| PR-0011 | `lot_sqft` | missed | 4380.0 from “4,380 ft²” | not found: not in the document | – |
| PR-0011 | `main_homes` | missed | 1 from “1” | unsupported: The label is there, but no value could be read beside it: How many main houses are there? | – |
| PR-0011 | `adus` | missed | 3 from “3” | not found: not in the document | – |
| PR-0011 | `bedrooms` | missed | 0 from “0” | unsupported: The label is there, but no value could be read beside it: How many bedrooms will the carriage house have? | – |
| PR-0011 | `cottage_sqft` | missed | 468.0 to 508.0 from “468 to 508 SF” | unsupported: The label is there, but no value could be read beside it: How much floor area is in the carriage house? | – |
| PR-0011 | `total_floor_sqft` | missed | 2676.0 from “2,676 sq. ft.” | unsupported: The label is there, but no value could be read beside it: What is the floor area of everything on the lot? | – |
| PR-0011 | `covered_sqft` | missed | 1935.0 from “1935 square feet” | unsupported: The label is there, but no value could be read beside it: How much of the lot do buildings cover? | – |
| PR-0011 | `height_ft` | missed | 37.0 from “37'-0"” | unsupported: The label is there, but no value could be read beside it: How tall is the carriage house? | – |
| PR-0011 | `front_setback_ft` | missed | 39.0 from “39 feet ±” | unsupported: The label is there, but no value could be read beside it: How far is it from the front line? | – |
| PR-0011 | `side_setback_average_ft` | missed | 3.0 from “3 ft” | unsupported: The label is there, but no value could be read beside it: How far is it from the side line, taking the mean? | – |
| PR-0011 | `rear_setback_ft` | missed | 25.0 from “25 feet” | unsupported: The label is there, but no value could be read beside it: Does an alley touch the rear line? | – |
| PR-0011 | `building_gap_ft` | missed | 29.0 from “29'” | unsupported: The label is there, but no value could be read beside it: How much room is there between house and carriage house? | – |
| PR-0012 | `main_homes` | missed | 1 from “1” | not found: not in the document | – |
| PR-0012 | `building_gap_ft` | missed | 16.0 from “16 ft” | not found: not in the document | – |
| PR-0013 | `application_date` | missed | 2026-02-06 from “February 6, 2026” | not found: not in the document | – |
| PR-0013 | `lot_sqft` | missed | 2910.0 from “2,910 SF” | not found: not in the document | – |
| PR-0013 | `main_homes` | missed | 1 from “1” | unsupported: The label is there, but no value could be read beside it: How many main houses are there? | – |
| PR-0013 | `adus` | missed | 1 from “1” | not found: not in the document | – |
| PR-0013 | `bedrooms` | missed | 3 from “3” | unsupported: The label is there, but no value could be read beside it: How many bedrooms will the carriage house have? | – |
| PR-0013 | `total_floor_sqft` | missed | 1498.0 from “1498 square feet” | unsupported: The label is there, but no value could be read beside it: What is the floor area of everything on the lot? | – |
| PR-0013 | `height_ft` | missed | 18.0 from “18.0 ft” | unsupported: The label is there, but no value could be read beside it: How tall is the carriage house? | – |
| PR-0013 | `roof_rise_per_12` | missed | 6.0 from “6/12” | unsupported: The label is there, but no value could be read beside it: What is the pitch of its roof? | – |
| PR-0013 | `front_setback_ft` | missed | 41.0 from “41.0 ft” | unsupported: The label is there, but no value could be read beside it: How far is it from the front line? | – |
| PR-0013 | `side_setback_average_ft` | missed | 2.5 from “2.5'” | unsupported: The label is there, but no value could be read beside it: How far is it from the side line, taking the mean? | – |
| PR-0013 | `side_setback_narrowest_ft` | missed | 2.5 from “2.5 feet” | not found: not in the document | – |
| PR-0013 | `rear_setback_ft` | missed | 13.0 from “13'-0"” | unsupported: The label is there, but no value could be read beside it: How far is it from the rear line? | – |
| PR-0014 | `application_date` | missed | 2026-03-30 from “Mar 30, 2026” | not found: not in the document | – |
| PR-0014 | `building_gap_ft` | missed | 15.5 from “15.5'” | not found: not in the document | – |
| PR-0015 | `application_date` | missed | 2026-12-02 from “2026-12-02” | not found: not in the document | – |
| PR-0015 | `lot_sqft` | missed | 3560.0 from “3,560 square feet” | not found: not in the document | – |
| PR-0015 | `main_homes` | missed | 1 from “1” | unsupported: The label is there, but no value could be read beside it: How many main houses are there? | – |
| PR-0015 | `adus` | missed | 1 from “1” | not found: not in the document | – |
| PR-0015 | `bedrooms` | missed | 2 from “2” | unsupported: The label is there, but no value could be read beside it: How many bedrooms will the carriage house have? | – |
| PR-0015 | `cottage_sqft` | missed | 320.0 from “320 ft²” | unsupported: The label is there, but no value could be read beside it: How much floor area is in the carriage house? | – |
| PR-0015 | `total_floor_sqft` | missed | 1217.0 from “1,217 sf” | unsupported: The label is there, but no value could be read beside it: What is the floor area of everythnig on the lot? | – |
| PR-0015 | `covered_sqft` | missed | 1478.0 from “1478 SF” | unsupported: The label is there, but no value could be read beside it: How much of the lot do buildings cover? | – |
| PR-0015 | `height_ft` | missed | 32.0 from “32 feet” | unsupported: The label is there, but no value could be read beside it: How tall is the carriage house? | – |
| PR-0015 | `roof_rise_per_12` | missed | 2.0 from “2 in 12” | unsupported: The label is there, but no value could be read beside it: What is the pitch of its roof? | – |
| PR-0015 | `front_setback_ft` | missed | 8.0 from “8.0 ft” | unsupported: The label is there, but no value could be read beside it: How far is it from the front line? | – |
| PR-0015 | `side_setback_average_ft` | missed | 8.0 from “8'-0"” | unsupported: The label is there, but no value could be read beside it: How far is it from the side line, taking the mean? | – |
| PR-0015 | `side_setback_narrowest_ft` | missed | 6.0 from “6'-0"” | not found: not in the document | – |
| PR-0015 | `rear_setback_ft` | missed | 20.0 from “20'” | unsupported: The label is there, but no value could be read beside it: Does an alley touch the rear line? | – |
| PR-0015 | `rear_on_alley` | missed | False from “N” | unsupported: The label is there, but no value could be read beside it: Does an alley touch the rear line? | – |
| PR-0015 | `building_gap_ft` | missed | 22.5 from “22.5 feet” | unsupported: The label is there, but no value could be read beside it: How much room is there between house and carriage house? | – |
| PR-0016 | `application_date` | missed | 2027-07-18 from “July 18, 2027” | not found: not in the document | – |
| PR-0016 | `main_homes` | missed | 1 from “1” | not found: not in the document | – |
| PR-0018 | `application_date` | missed | 2027-10-06 from “10/6/2027” | not found: not in the document | – |
| PR-0018 | `main_homes` | missed | 2 from “2” | not found: not in the document | – |
| PR-0019 | `lot_sqft` | missed | 6365.0 from “6,365 SF” | not found: not in the document | – |
| PR-0019 | `main_homes` | missed | 1 from “1” | unsupported: The label is there, but no value could be read beside it: How many main houses are there? | – |
| PR-0019 | `bedrooms` | missed | 3 from “3” | unsupported: The label is there, but no value could be read beside it: How many bedrooms will the carriage house have? | – |
| PR-0019 | `cottage_sqft` | missed | 425.0 from “about 425 SF” | unsupported: The label is there, but no value could be read beside it: How much floor area is in the carriage house? | – |
| PR-0019 | `covered_sqft` | missed | 1762.0 from “1762 SF” | unsupported: The label is there, but no value could be read beside it: How much of the lot do buildings cover? | – |
| PR-0019 | `roof_rise_per_12` | missed | 12.0 from “12 in 12” | unsupported: The label is there, but no value could be read beside it: What is the pitch of its roof? | – |
| PR-0019 | `front_setback_ft` | missed | 25.0 from “25.0 ft” | unsupported: The label is there, but no value could be read beside it: How far is it from the front line? | – |
| PR-0019 | `side_setback_average_ft` | missed | 8.0 from “8.0 ft” | unsupported: The label is there, but no value could be read beside it: How far is it from the side line, taking the mean? | – |
| PR-0019 | `side_setback_narrowest_ft` | missed | 8.0 from “8 ft” | not found: not in the document | – |
| PR-0019 | `rear_setback_ft` | missed | 9.0 from “9 feet” | unsupported: The label is there, but no value could be read beside it: How far is it from the rear line? | – |
| PR-0020 | `application_date` | missed | 2026-09-05 from “Sep 5, 2026” | not found: not in the document | – |
| PR-0020 | `main_homes` | missed | 1 from “1” | not found: not in the document | – |
| PR-0001 | `cottage_sqft` | unclear not noticed | ambiguous: “650 sf” | not found: not in the document | – |
| PR-0001 | `covered_sqft` | unclear not noticed | ambiguous: “650 sf” | not found: not in the document | – |
| PR-0004 | `front_setback_ft` | unclear not noticed | ambiguous: “0'-6"” | not found: not in the document | – |
| PR-0004 | `side_setback_average_ft` | unclear not noticed | ambiguous: “0'-6"” | not found: not in the document | – |
| PR-0013 | `cottage_sqft` | unclear not noticed | ambiguous: “518 sq. ft.” | not found: not in the document | – |
| PR-0013 | `covered_sqft` | unclear not noticed | ambiguous: “518 sq. ft.” | not found: not in the document | – |
| PR-0014 | `adus` | unclear not noticed | there, but unreadable | not found: not in the document | – |
