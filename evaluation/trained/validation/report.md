# Score of “trained model 2” on validation

Made by `python -m evaluation.score --reader trained --split validation`. Do not edit it.
[docs/baseline.md](../../../docs/baseline.md) explains every number.

The unit is one field of one document. All documents are made up.

| Measure | All 200 PDFs | Without failed PDFs |
| --- | --- | --- |
| Right result, all fields | 61.6% (1972/3200) | 64.8% (1971/3040) |
| Same words and value | 60.3% (1692/2806) | 63.2% (1692/2676) |
| Same value after changing units | 60.3% (1693/2806) | 63.3% (1693/2676) |
| Precision | 98.5% (1693/1719) | 98.5% (1693/1719) |
| Recall | 60.3% (1693/2806) | 63.3% (1693/2676) |
| Missing fields recognised | 73.6% (254/345) | 79.4% (254/320) |
| False values | 6.4% (22/345) | 6.9% (22/320) |
| Unclear fields flagged | 51.0% (25/49) | 54.5% (24/44) |
| F1 | 0.748 | 0.770 |
| Said ambiguous | 626 | 626 |

Special cases right: 95.0% (190/200).

Failed PDFs: 10.
- VA-0001: This PDF has no text inside. It may be a scan.
- VA-0010: This PDF has no text inside. It may be a scan.
- VA-0018: This PDF has no text inside. It may be a scan.
- VA-0045: This PDF has no text inside. It may be a scan.
- VA-0135: This PDF has no text inside. It may be a scan.
- VA-0139: This PDF has no text inside. It may be a scan.
- VA-0148: This PDF has no text inside. It may be a scan.
- VA-0156: This PDF has no text inside. It may be a scan.
- VA-0189: This PDF has no text inside. It may be a scan.
- VA-0199: This PDF has no text inside. It may be a scan.

## By field

| Field | Right result | Same words | Same value | Precision | F1 | Mistakes |
| --- | --- | --- | --- | --- | --- | --- |
| `application_date` | 95.0% (190/200) | 94.8% (164/173) | 94.8% (164/173) | 100.0% (164/164) | 0.973 | 9 missed, 1 false alarm |
| `lot_sqft` | 32.0% (64/200) | 25.6% (45/176) | 25.6% (45/176) | 91.8% (45/49) | 0.400 | 1 wrong value, 91 missed, 39 called ambiguous, 2 false value, 1 false alarm, 1 chose anyway, 1 unclear not noticed |
| `main_homes` | 94.5% (189/200) | 95.5% (171/179) | 95.5% (171/179) | 100.0% (171/171) | 0.977 | 8 missed, 2 false alarm, 1 unclear not noticed |
| `adus` | 95.0% (190/200) | 94.8% (163/172) | 94.8% (163/172) | 100.0% (163/163) | 0.973 | 9 missed, 1 false alarm |
| `bedrooms` | 41.0% (82/200) | 44.6% (75/168) | 45.2% (76/168) | 80.8% (76/94) | 0.580 | 8 missed, 84 called ambiguous, 18 false value, 7 false alarm, 1 unclear not noticed |
| `cottage_sqft` | 92.5% (185/200) | 93.8% (168/179) | 93.8% (168/179) | 100.0% (168/168) | 0.968 | 9 missed, 2 called ambiguous, 1 false alarm, 3 unclear not noticed |
| `total_floor_sqft` | 9.5% (19/200) | 0.0% (0/174) | 0.0% (0/174) | – | 0.000 | 122 missed, 52 called ambiguous, 4 false alarm, 3 unclear not noticed |
| `covered_sqft` | 24.5% (49/200) | 23.5% (42/179) | 23.5% (42/179) | 91.3% (42/46) | 0.373 | 2 wrong value, 9 missed, 126 called ambiguous, 2 false value, 11 false alarm, 1 unclear not noticed |
| `height_ft` | 10.5% (21/200) | 0.0% (0/178) | 0.0% (0/178) | – | 0.000 | 178 missed, 1 false alarm |
| `roof_rise_per_12` | 95.5% (191/200) | 95.5% (169/177) | 95.5% (169/177) | 100.0% (169/169) | 0.977 | 8 missed, 1 false alarm |
| `front_setback_ft` | 51.0% (102/200) | 47.7% (84/176) | 47.7% (84/176) | 100.0% (84/84) | 0.646 | 5 missed, 87 called ambiguous, 3 false alarm, 3 unclear not noticed |
| `side_setback_average_ft` | 66.0% (132/200) | 74.1% (120/162) | 74.1% (120/162) | 100.0% (120/120) | 0.851 | 7 missed, 35 called ambiguous, 23 false alarm, 3 unclear not noticed |
| `side_setback_narrowest_ft` | 28.0% (56/200) | 24.7% (45/182) | 24.7% (45/182) | 100.0% (45/45) | 0.397 | 8 missed, 129 called ambiguous, 1 false alarm, 6 unclear not noticed |
| `rear_setback_ft` | 91.0% (182/200) | 94.3% (166/176) | 94.3% (166/176) | 100.0% (166/166) | 0.971 | 10 missed, 8 false alarm |
| `rear_on_alley` | 94.5% (189/200) | 94.4% (168/178) | 94.4% (168/178) | 100.0% (168/168) | 0.971 | 10 missed, 1 unclear not noticed |
| `building_gap_ft` | 65.5% (131/200) | 63.3% (112/177) | 63.3% (112/177) | 100.0% (112/112) | 0.775 | 63 missed, 2 called ambiguous, 4 false alarm |

## By document

| PDF | Layout | Harder because of | Right result | Same value | Mistakes |
| --- | --- | --- | --- | --- | --- |
| VA-0001 | memo | missing fields, repeated values, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/14) | 14 missed, 2 false alarm |
| VA-0002 | leaders | illegible value | 62.5% (10/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous, 1 chose anyway |
| VA-0003 | memo | missing fields, competing numbers | 62.5% (10/16) | 53.8% (7/13) | 2 missed, 4 called ambiguous |
| VA-0004 | leaders | – | 68.8% (11/16) | 68.8% (11/16) | 3 missed, 2 called ambiguous |
| VA-0005 | memo | missing fields | 75.0% (12/16) | 70.0% (7/10) | 2 missed, 1 called ambiguous, 1 false value |
| VA-0006 | leaders | missing fields, misspelled label, competing numbers | 75.0% (12/16) | 80.0% (12/15) | 3 missed, 1 false value |
| VA-0007 | memo | missing fields, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous |
| VA-0008 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0009 | memo | missing fields, repeated values | 62.5% (10/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous |
| VA-0010 | leaders | missing fields, repeated values, scanned page | 0.0% (0/16) | 0.0% (0/13) | 13 missed, 3 false alarm |
| VA-0011 | memo | missing fields, repeated values, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous |
| VA-0012 | leaders | competing numbers | 68.8% (11/16) | 68.8% (11/16) | 3 missed, 2 called ambiguous |
| VA-0013 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0014 | leaders | missing fields, conflicting values, misspelled label | 75.0% (12/16) | 66.7% (8/12) | 1 wrong value, 3 missed |
| VA-0015 | memo | missing fields, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0016 | leaders | missing fields, repeated values, ambiguous label | 68.8% (11/16) | 78.6% (11/14) | 1 missed, 2 called ambiguous, 2 unclear not noticed |
| VA-0017 | memo | missing fields, approximate value, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0018 | leaders | missing fields, repeated values, range, scanned page | 0.0% (0/16) | 0.0% (0/11) | 11 missed, 5 false alarm |
| VA-0019 | memo | missing fields, repeated values, range, competing numbers | 62.5% (10/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous |
| VA-0020 | leaders | missing fields, competing numbers | 75.0% (12/16) | 76.9% (10/13) | 1 missed, 2 called ambiguous, 1 false value |
| VA-0021 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0022 | leaders | competing numbers | 75.0% (12/16) | 75.0% (12/16) | 2 missed, 2 called ambiguous |
| VA-0023 | memo | missing fields, repeated values, misspelled label, competing numbers | 75.0% (12/16) | 75.0% (9/12) | 1 missed, 2 called ambiguous, 1 false value |
| VA-0024 | leaders | missing fields, approximate value, competing numbers | 87.5% (14/16) | 81.8% (9/11) | 1 missed, 1 called ambiguous |
| VA-0025 | memo | missing fields, misspelled label, competing numbers | 62.5% (10/16) | 64.3% (9/14) | 1 missed, 4 called ambiguous, 1 false value |
| VA-0026 | leaders | missing fields, repeated values, competing numbers | 56.2% (9/16) | 58.3% (7/12) | 2 missed, 3 called ambiguous, 1 false value, 1 false alarm |
| VA-0027 | memo | missing fields, repeated values, illegible value, competing numbers | 81.2% (13/16) | 83.3% (10/12) | 1 missed, 1 called ambiguous, 1 unclear not noticed |
| VA-0028 | leaders | missing fields, repeated values, approximate value, competing numbers | 87.5% (14/16) | 85.7% (12/14) | 1 missed, 1 called ambiguous |
| VA-0029 | memo | missing fields | 50.0% (8/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0030 | leaders | missing fields, misspelled label | 93.8% (15/16) | 93.3% (14/15) | 1 called ambiguous |
| VA-0031 | memo | – | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0032 | leaders | – | 75.0% (12/16) | 75.0% (12/16) | 1 missed, 3 called ambiguous |
| VA-0033 | memo | missing fields, repeated values, approximate value, misspelled label, competing numbers | 62.5% (10/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous |
| VA-0034 | leaders | missing fields, conflicting values, illegible value | 75.0% (12/16) | 80.0% (8/10) | 2 missed, 1 false alarm, 1 unclear not noticed |
| VA-0035 | memo | missing fields, competing numbers | 68.8% (11/16) | 61.5% (8/13) | 2 missed, 3 called ambiguous |
| VA-0036 | leaders | competing numbers | 62.5% (10/16) | 62.5% (10/16) | 3 missed, 3 called ambiguous |
| VA-0037 | memo | missing fields, repeated values, competing numbers | 62.5% (10/16) | 66.7% (10/15) | 3 missed, 2 called ambiguous, 1 false alarm |
| VA-0038 | leaders | missing fields, competing numbers | 56.2% (9/16) | 50.0% (6/12) | 2 missed, 4 called ambiguous, 1 false value |
| VA-0039 | memo | missing fields, range, competing numbers | 56.2% (9/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous, 1 false alarm |
| VA-0040 | leaders | missing fields, competing numbers | 75.0% (12/16) | 80.0% (12/15) | 2 missed, 1 called ambiguous, 1 false value |
| VA-0041 | memo | missing fields, competing numbers | 62.5% (10/16) | 64.3% (9/14) | 2 missed, 3 called ambiguous, 1 false value |
| VA-0042 | leaders | missing fields | 75.0% (12/16) | 71.4% (10/14) | 2 missed, 2 called ambiguous |
| VA-0043 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous, 1 false value |
| VA-0044 | leaders | missing fields, competing numbers | 68.8% (11/16) | 61.5% (8/13) | 1 missed, 4 called ambiguous |
| VA-0045 | memo | missing fields, repeated values, conflicting values, scanned page | 0.0% (0/16) | 0.0% (0/12) | 12 missed, 3 false alarm, 1 unclear not noticed |
| VA-0046 | leaders | missing fields, misspelled label, competing numbers | 75.0% (12/16) | 78.6% (11/14) | 1 missed, 2 called ambiguous, 1 false alarm |
| VA-0047 | memo | missing fields, conflicting values, ambiguous label, competing numbers | 62.5% (10/16) | 54.5% (6/11) | 3 missed, 2 called ambiguous, 1 false alarm |
| VA-0048 | leaders | missing fields, repeated values | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0049 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 53.8% (7/13) | 3 missed, 3 called ambiguous, 1 false alarm |
| VA-0050 | leaders | range, competing numbers | 75.0% (12/16) | 75.0% (12/16) | 2 missed, 2 called ambiguous |
| VA-0051 | memo | range | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0052 | leaders | missing fields, approximate value, range, illegible value, competing numbers | 62.5% (10/16) | 64.3% (9/14) | 2 missed, 3 called ambiguous, 1 unclear not noticed |
| VA-0053 | memo | missing fields, approximate value, conflicting values, competing numbers | 62.5% (10/16) | 53.8% (7/13) | 2 missed, 4 called ambiguous |
| VA-0054 | leaders | missing fields, competing numbers | 68.8% (11/16) | 69.2% (9/13) | 2 missed, 2 called ambiguous, 1 false alarm |
| VA-0055 | memo | missing fields, conflicting values, competing numbers | 62.5% (10/16) | 63.6% (7/11) | 2 missed, 2 called ambiguous, 1 false alarm, 1 unclear not noticed |
| VA-0056 | leaders | missing fields | 68.8% (11/16) | 66.7% (10/15) | 1 missed, 4 called ambiguous |
| VA-0057 | memo | missing fields, illegible value, misspelled label, competing numbers | 56.2% (9/16) | 57.1% (8/14) | 3 missed, 3 called ambiguous, 1 unclear not noticed |
| VA-0058 | leaders | missing fields, approximate value | 75.0% (12/16) | 69.2% (9/13) | 2 missed, 2 called ambiguous |
| VA-0059 | memo | missing fields, ambiguous label, competing numbers | 56.2% (9/16) | 46.2% (6/13) | 3 missed, 4 called ambiguous |
| VA-0060 | leaders | missing fields, repeated values, competing numbers | 87.5% (14/16) | 86.7% (13/15) | 2 missed |
| VA-0061 | memo | missing fields, repeated values, approximate value, ambiguous label, competing numbers | 56.2% (9/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous |
| VA-0062 | leaders | missing fields, conflicting values | 75.0% (12/16) | 69.2% (9/13) | 2 missed, 2 called ambiguous |
| VA-0063 | memo | missing fields, approximate value, misspelled label | 68.8% (11/16) | 61.5% (8/13) | 3 missed, 2 called ambiguous |
| VA-0064 | leaders | missing fields | 56.2% (9/16) | 53.3% (8/15) | 2 missed, 5 called ambiguous |
| VA-0065 | memo | missing fields, repeated values, range | 62.5% (10/16) | 58.3% (7/12) | 2 missed, 3 called ambiguous, 1 false value |
| VA-0066 | leaders | – | 81.2% (13/16) | 81.2% (13/16) | 1 missed, 2 called ambiguous |
| VA-0067 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 50.0% (6/12) | 3 missed, 3 called ambiguous, 1 false alarm |
| VA-0068 | leaders | missing fields, illegible value, competing numbers | 62.5% (10/16) | 54.5% (6/11) | 3 missed, 2 called ambiguous, 1 unclear not noticed |
| VA-0069 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0070 | leaders | missing fields, competing numbers | 81.2% (13/16) | 72.7% (8/11) | 2 missed, 1 called ambiguous |
| VA-0071 | memo | missing fields, competing numbers | 56.2% (9/16) | 58.3% (7/12) | 2 missed, 3 called ambiguous, 2 false alarm |
| VA-0072 | leaders | – | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0073 | memo | missing fields, repeated values | 56.2% (9/16) | 57.1% (8/14) | 3 missed, 3 called ambiguous, 1 false alarm |
| VA-0074 | leaders | missing fields, repeated values, approximate value, competing numbers | 62.5% (10/16) | 69.2% (9/13) | 1 missed, 3 called ambiguous, 1 false value, 1 false alarm |
| VA-0075 | memo | missing fields, repeated values, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0076 | leaders | missing fields, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 1 missed, 5 called ambiguous |
| VA-0077 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0078 | leaders | missing fields, competing numbers | 56.2% (9/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous, 1 false alarm |
| VA-0079 | memo | missing fields, repeated values, approximate value, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0080 | leaders | missing fields, repeated values, ambiguous label, competing numbers | 68.8% (11/16) | 76.9% (10/13) | 2 missed, 1 called ambiguous, 1 false value, 1 unclear not noticed |
| VA-0081 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0082 | leaders | repeated values, conflicting values, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous |
| VA-0083 | memo | missing fields, range, conflicting values | 81.2% (13/16) | 76.9% (10/13) | 2 missed, 1 called ambiguous |
| VA-0084 | leaders | missing fields, repeated values | 56.2% (9/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous, 1 false value |
| VA-0085 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0086 | leaders | missing fields | 68.8% (11/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous |
| VA-0087 | memo | missing fields, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous |
| VA-0088 | leaders | missing fields, repeated values, conflicting values, competing numbers | 68.8% (11/16) | 64.3% (9/14) | 2 missed, 3 called ambiguous |
| VA-0089 | memo | missing fields | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0090 | leaders | missing fields, repeated values, competing numbers | 68.8% (11/16) | 71.4% (10/14) | 2 missed, 2 called ambiguous, 1 false alarm |
| VA-0091 | memo | missing fields, repeated values, misspelled label | 50.0% (8/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0092 | leaders | missing fields | 62.5% (10/16) | 50.0% (6/12) | 2 missed, 4 called ambiguous |
| VA-0093 | memo | repeated values, competing numbers | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0094 | leaders | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 2 missed, 5 called ambiguous |
| VA-0095 | memo | missing fields, range | 62.5% (10/16) | 57.1% (8/14) | 3 missed, 3 called ambiguous |
| VA-0096 | leaders | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 2 missed, 5 called ambiguous |
| VA-0097 | memo | missing fields, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous |
| VA-0098 | leaders | missing fields, range, competing numbers | 93.8% (15/16) | 91.7% (11/12) | 1 missed |
| VA-0099 | memo | missing fields, competing numbers | 62.5% (10/16) | 58.3% (7/12) | 1 missed, 4 called ambiguous, 1 false alarm |
| VA-0100 | leaders | competing numbers | 75.0% (12/16) | 75.0% (12/16) | 1 missed, 3 called ambiguous |
| VA-0101 | memo | missing fields, competing numbers | 56.2% (9/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous |
| VA-0102 | leaders | missing fields, approximate value, competing numbers | 81.2% (13/16) | 80.0% (12/15) | 2 missed, 1 called ambiguous |
| VA-0103 | memo | missing fields, misspelled label, competing numbers | 50.0% (8/16) | 61.5% (8/13) | 2 missed, 3 called ambiguous, 2 false value, 1 false alarm |
| VA-0104 | leaders | missing fields, approximate value, competing numbers | 68.8% (11/16) | 69.2% (9/13) | 1 missed, 3 called ambiguous, 1 false value |
| VA-0105 | memo | missing fields | 68.8% (11/16) | 66.7% (10/15) | 3 missed, 2 called ambiguous |
| VA-0106 | leaders | missing fields | 62.5% (10/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous |
| VA-0107 | memo | missing fields, competing numbers | 50.0% (8/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0108 | leaders | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 2 missed, 5 called ambiguous |
| VA-0109 | memo | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0110 | leaders | missing fields | 87.5% (14/16) | 86.7% (13/15) | 2 called ambiguous |
| VA-0111 | memo | missing fields, range, ambiguous label, competing numbers | 56.2% (9/16) | 53.8% (7/13) | 2 missed, 4 called ambiguous, 1 unclear not noticed |
| VA-0112 | leaders | missing fields, competing numbers | 68.8% (11/16) | 64.3% (9/14) | 2 missed, 3 called ambiguous |
| VA-0113 | memo | – | 62.5% (10/16) | 62.5% (10/16) | 3 missed, 3 called ambiguous |
| VA-0114 | leaders | missing fields, competing numbers | 56.2% (9/16) | 50.0% (7/14) | 2 missed, 5 called ambiguous |
| VA-0115 | memo | missing fields, repeated values, range, misspelled label, competing numbers | 56.2% (9/16) | 57.1% (8/14) | 3 missed, 3 called ambiguous, 1 false alarm |
| VA-0116 | leaders | missing fields | 75.0% (12/16) | 71.4% (10/14) | 3 missed, 1 called ambiguous |
| VA-0117 | memo | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0118 | leaders | missing fields, competing numbers | 68.8% (11/16) | 69.2% (9/13) | 2 missed, 2 called ambiguous, 1 false alarm |
| VA-0119 | memo | missing fields | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0120 | leaders | missing fields, repeated values, competing numbers | 87.5% (14/16) | 86.7% (13/15) | 2 missed |
| VA-0121 | memo | missing fields, competing numbers | 62.5% (10/16) | 53.8% (7/13) | 2 missed, 4 called ambiguous |
| VA-0122 | leaders | conflicting values, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 1 missed, 6 called ambiguous |
| VA-0123 | memo | competing numbers | 62.5% (10/16) | 62.5% (10/16) | 3 missed, 3 called ambiguous |
| VA-0124 | leaders | missing fields, repeated values, range, ambiguous label, competing numbers | 81.2% (13/16) | 76.9% (10/13) | 1 missed, 2 called ambiguous |
| VA-0125 | memo | missing fields, conflicting values, ambiguous label, illegible value | 68.8% (11/16) | 63.6% (7/11) | 3 missed, 1 called ambiguous, 1 unclear not noticed |
| VA-0126 | leaders | missing fields, illegible value, competing numbers | 68.8% (11/16) | 66.7% (8/12) | 3 missed, 1 called ambiguous, 1 unclear not noticed |
| VA-0127 | memo | missing fields, competing numbers | 56.2% (9/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous |
| VA-0128 | leaders | missing fields, repeated values, competing numbers | 62.5% (10/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous |
| VA-0129 | memo | missing fields | 62.5% (10/16) | 64.3% (9/14) | 3 missed, 2 called ambiguous, 1 false alarm |
| VA-0130 | leaders | missing fields, range, competing numbers | 75.0% (12/16) | 73.3% (11/15) | 3 missed, 1 called ambiguous |
| VA-0131 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0132 | leaders | missing fields, repeated values, approximate value | 75.0% (12/16) | 73.3% (11/15) | 2 missed, 2 called ambiguous |
| VA-0133 | memo | missing fields, repeated values, competing numbers | 50.0% (8/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0134 | leaders | competing numbers | 87.5% (14/16) | 87.5% (14/16) | 2 missed |
| VA-0135 | memo | missing fields, approximate value, scanned page | 0.0% (0/16) | 0.0% (0/14) | 14 missed, 2 false alarm |
| VA-0136 | leaders | missing fields, competing numbers | 75.0% (12/16) | 63.6% (7/11) | 4 called ambiguous |
| VA-0137 | memo | missing fields, competing numbers | 50.0% (8/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0138 | leaders | missing fields, competing numbers | 62.5% (10/16) | 50.0% (6/12) | 2 missed, 4 called ambiguous |
| VA-0139 | memo | missing fields, approximate value, misspelled label, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/12) | 12 missed, 4 false alarm |
| VA-0140 | leaders | missing fields, ambiguous label, competing numbers | 68.8% (11/16) | 75.0% (9/12) | 1 missed, 2 called ambiguous, 2 unclear not noticed |
| VA-0141 | memo | missing fields, repeated values, competing numbers | 68.8% (11/16) | 64.3% (9/14) | 3 missed, 2 called ambiguous |
| VA-0142 | leaders | missing fields | 56.2% (9/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous, 1 false alarm |
| VA-0143 | memo | missing fields | 56.2% (9/16) | 46.2% (6/13) | 3 missed, 4 called ambiguous |
| VA-0144 | leaders | repeated values | 75.0% (12/16) | 75.0% (12/16) | 2 missed, 2 called ambiguous |
| VA-0145 | memo | range | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0146 | leaders | missing fields, conflicting values, competing numbers | 62.5% (10/16) | 58.3% (7/12) | 3 missed, 2 called ambiguous, 1 false alarm |
| VA-0147 | memo | missing fields | 68.8% (11/16) | 64.3% (9/14) | 2 missed, 3 called ambiguous |
| VA-0148 | leaders | missing fields, range, scanned page | 0.0% (0/16) | 0.0% (0/15) | 15 missed, 1 false alarm |
| VA-0149 | memo | repeated values, range, competing numbers | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0150 | leaders | missing fields, competing numbers | 81.2% (13/16) | 80.0% (12/15) | 1 missed, 2 called ambiguous |
| VA-0151 | memo | missing fields, misspelled label, competing numbers | 62.5% (10/16) | 53.8% (7/13) | 2 missed, 4 called ambiguous |
| VA-0152 | leaders | missing fields, approximate value, competing numbers | 62.5% (10/16) | 57.1% (8/14) | 3 missed, 3 called ambiguous |
| VA-0153 | memo | missing fields, approximate value, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0154 | leaders | missing fields, repeated values, competing numbers | 62.5% (10/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous, 1 false value |
| VA-0155 | memo | missing fields, illegible value, competing numbers | 62.5% (10/16) | 61.5% (8/13) | 2 missed, 3 called ambiguous, 1 unclear not noticed |
| VA-0156 | leaders | missing fields, ambiguous label, illegible value, scanned page | 6.2% (1/16) | 0.0% (0/10) | 10 missed, 2 false alarm, 3 unclear not noticed |
| VA-0157 | memo | missing fields, approximate value | 62.5% (10/16) | 61.5% (8/13) | 2 missed, 3 called ambiguous, 1 false alarm |
| VA-0158 | leaders | missing fields, repeated values, approximate value, competing numbers | 50.0% (8/16) | 50.0% (7/14) | 2 missed, 5 called ambiguous, 1 false alarm |
| VA-0159 | memo | missing fields, repeated values, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0160 | leaders | missing fields, repeated values, conflicting values, illegible value | 62.5% (10/16) | 58.3% (7/12) | 2 missed, 3 called ambiguous, 1 unclear not noticed |
| VA-0161 | memo | missing fields, competing numbers | 56.2% (9/16) | 57.1% (8/14) | 3 missed, 3 called ambiguous, 1 false value |
| VA-0162 | leaders | missing fields, competing numbers | 68.8% (11/16) | 64.3% (9/14) | 3 missed, 2 called ambiguous |
| VA-0163 | memo | missing fields, repeated values, approximate value | 62.5% (10/16) | 57.1% (8/14) | 3 missed, 3 called ambiguous |
| VA-0164 | leaders | missing fields, repeated values | 68.8% (11/16) | 71.4% (10/14) | 2 missed, 2 called ambiguous, 1 false alarm |
| VA-0165 | memo | missing fields, repeated values | 68.8% (11/16) | 58.3% (7/12) | 1 missed, 4 called ambiguous |
| VA-0166 | leaders | missing fields | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0167 | memo | repeated values, misspelled label, competing numbers | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0168 | leaders | missing fields, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous |
| VA-0169 | memo | – | 62.5% (10/16) | 62.5% (10/16) | 3 missed, 3 called ambiguous |
| VA-0170 | leaders | missing fields, repeated values | 68.8% (11/16) | 71.4% (10/14) | 1 missed, 3 called ambiguous, 1 false alarm |
| VA-0171 | memo | missing fields | 50.0% (8/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0172 | leaders | missing fields, misspelled label, competing numbers | 68.8% (11/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous |
| VA-0173 | memo | missing fields, illegible value, competing numbers | 62.5% (10/16) | 58.3% (7/12) | 2 missed, 3 called ambiguous, 1 unclear not noticed |
| VA-0174 | leaders | missing fields, competing numbers | 68.8% (11/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous |
| VA-0175 | memo | approximate value, competing numbers | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0176 | leaders | missing fields, approximate value | 68.8% (11/16) | 66.7% (8/12) | 2 missed, 2 called ambiguous, 1 false alarm |
| VA-0177 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0178 | leaders | – | 68.8% (11/16) | 68.8% (11/16) | 2 missed, 3 called ambiguous |
| VA-0179 | memo | missing fields, competing numbers | 62.5% (10/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous |
| VA-0180 | leaders | missing fields, competing numbers | 68.8% (11/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous |
| VA-0181 | memo | missing fields | 62.5% (10/16) | 61.5% (8/13) | 2 missed, 3 called ambiguous, 1 false value |
| VA-0182 | leaders | missing fields, competing numbers | 68.8% (11/16) | 66.7% (10/15) | 3 missed, 2 called ambiguous |
| VA-0183 | memo | missing fields | 68.8% (11/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous |
| VA-0184 | leaders | missing fields, repeated values, competing numbers | 56.2% (9/16) | 69.2% (9/13) | 2 missed, 2 called ambiguous, 3 false alarm |
| VA-0185 | memo | missing fields, repeated values, competing numbers | 50.0% (8/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0186 | leaders | missing fields | 56.2% (9/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous, 1 false alarm |
| VA-0187 | memo | missing fields, ambiguous label, competing numbers | 62.5% (10/16) | 75.0% (9/12) | 2 missed, 1 called ambiguous, 1 false alarm, 2 unclear not noticed |
| VA-0188 | leaders | missing fields | 68.8% (11/16) | 66.7% (10/15) | 3 missed, 2 called ambiguous |
| VA-0189 | memo | approximate value, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/16) | 16 missed |
| VA-0190 | leaders | missing fields, misspelled label, competing numbers | 75.0% (12/16) | 73.3% (11/15) | 1 missed, 3 called ambiguous |
| VA-0191 | memo | missing fields, repeated values | 56.2% (9/16) | 50.0% (6/12) | 3 missed, 3 called ambiguous, 1 false value |
| VA-0192 | leaders | missing fields, approximate value, competing numbers | 62.5% (10/16) | 64.3% (9/14) | 2 missed, 3 called ambiguous, 1 false value |
| VA-0193 | memo | missing fields, misspelled label, competing numbers | 56.2% (9/16) | 57.1% (8/14) | 3 missed, 3 called ambiguous, 1 false alarm |
| VA-0194 | leaders | missing fields, repeated values, range | 62.5% (10/16) | 66.7% (10/15) | 1 wrong value, 3 missed, 1 called ambiguous, 1 false alarm |
| VA-0195 | memo | misspelled label, competing numbers | 62.5% (10/16) | 62.5% (10/16) | 2 missed, 4 called ambiguous |
| VA-0196 | leaders | missing fields, misspelled label, competing numbers | 56.2% (9/16) | 46.2% (6/13) | 1 wrong value, 2 missed, 4 called ambiguous |
| VA-0197 | memo | – | 62.5% (10/16) | 62.5% (10/16) | 3 missed, 3 called ambiguous |
| VA-0198 | leaders | missing fields, range, misspelled label, competing numbers | 50.0% (8/16) | 53.3% (8/15) | 2 missed, 5 called ambiguous, 1 false alarm |
| VA-0199 | memo | missing fields, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/13) | 13 missed, 3 false alarm |
| VA-0200 | leaders | missing fields | 56.2% (9/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous, 1 false alarm |

## Every mistake, worst first

Fields of a failed PDF are left out here.

| PDF | Field | Result | Right answer | Reader | Evidence |
| --- | --- | --- | --- | --- | --- |
| VA-0194 | `covered_sqft` | wrong value | 1708.0 from “1,708 sf” | found: 4140.0 from “4140 ft²” | p. 2: The land we own covers 4140 ft². |
| VA-0196 | `lot_sqft` | wrong value | 6708.24 from “0.154 ac” | found: 1746.0 from “1,746 SF” | p. 2: Roofed area on the lot … 1,746 SF |
| VA-0014 | `covered_sqft` | wrong value | 1616.0 from “1,616 ft²” | found: 2760.0 from “2760 sf” | p. 2: The land we own covers 2760 sf. |
| VA-0005 | `bedrooms` | false value | not in the document | found: 2 from “2” | p. 1: The main residence has 2 sleeping rooms and is 23 ft tall. |
| VA-0006 | `bedrooms` | false value | not in the document | found: 2 from “2” | p. 1: Main residence: sleeping rooms … 2 |
| VA-0020 | `lot_sqft` | false value | not in the document | found: 1438.0 from “1438 square feet” | p. 2: Roofed area on the lot … 1438 square feet |
| VA-0023 | `bedrooms` | false value | not in the document | found: 4 from “4” | p. 1: Main residence: sleeping rooms: 4. |
| VA-0025 | `bedrooms` | false value | not in the document | found: 6 from “6” | p. 1: Main residence: sleeping rooms: 6. |
| VA-0026 | `bedrooms` | false value | not in the document | found: 2 from “2” | p. 1: Main residence: sleeping rooms … 2 |
| VA-0038 | `bedrooms` | false value | not in the document | found: 6 from “6” | p. 2: Main residence: sleeping rooms … 6 |
| VA-0040 | `bedrooms` | false value | not in the document | found: 6 from “6” | p. 1: Main residence: sleeping rooms … 6 |
| VA-0041 | `bedrooms` | false value | not in the document | found: 6 from “6” | p. 2: Main residence: sleeping rooms: 6. |
| VA-0043 | `bedrooms` | false value | not in the document | found: 5 from “5” | p. 2: The main residence has 5 sleeping rooms and is 29 ft tall. |
| VA-0065 | `bedrooms` | false value | not in the document | found: 2 from “2” | p. 1: The main residence has 2 sleeping rooms and is 23 ft tall. |
| VA-0074 | `bedrooms` | false value | not in the document | found: 4 from “4” | p. 2: The main residence has 4 sleeping rooms and is 24 ft tall. |
| VA-0080 | `bedrooms` | false value | not in the document | found: 5 from “5” | p. 1: Main residence: sleeping rooms … 5 |
| VA-0084 | `lot_sqft` | false value | not in the document | found: 1578.0 from “1,578 SF” | p. 1: Roofed area on the lot … 1,578 SF |
| VA-0103 | `bedrooms` | false value | not in the document | found: 3 from “3” | p. 1: The main residence has 3 sleeping rooms and is 33 ft tall. |
| VA-0103 | `covered_sqft` | false value | not in the document | found: 1596.0 from “1,596 SF” | p. 1: Taking every building and every floor, we reach 1,596 SF. |
| VA-0104 | `bedrooms` | false value | not in the document | found: 4 from “4” | p. 1: Main residence: sleeping rooms … 4 |
| VA-0154 | `bedrooms` | false value | not in the document | found: 3 from “3” | p. 2: The main residence has 3 sleeping rooms and is 29 ft tall. |
| VA-0161 | `bedrooms` | false value | not in the document | found: 6 from “6” | p. 1: The main residence has 6 sleeping rooms and is 29 ft tall. |
| VA-0181 | `covered_sqft` | false value | not in the document | found: 5973.0 from “5973 SF” | p. 1: The land we own covers 5973 SF. |
| VA-0191 | `bedrooms` | false value | not in the document | found: 6 from “6” | p. 1: The main residence has 6 sleeping rooms and is 32 ft tall. |
| VA-0192 | `bedrooms` | false value | not in the document | found: 6 from “6” | p. 1: The main residence has 6 sleeping rooms and is 23 ft tall. |
| VA-0002 | `lot_sqft` | chose anyway | there, but unreadable | found: 1711.0 from “1,711 ft²” | p. 1: Roofed area on the lot … 1,711 ft² |
| VA-0002 | `total_floor_sqft` | called ambiguous | 2228.0 from “2,228 sq. ft.” | ambiguous: ambiguous: “2,228 sq. ft.” | p. 1: All floors, all buildings … 2,228 sq. ft. |
| VA-0002 | `covered_sqft` | called ambiguous | 1711.0 from “1,711 ft²” | ambiguous: ambiguous: “2,228 sq. ft.” | p. 1: All floors, all buildings … 2,228 sq. ft. |
| VA-0002 | `side_setback_narrowest_ft` | called ambiguous | 3.0 from “3'-0"” | ambiguous: ambiguous: “3'-0"” | p. 1: Side boundary at nearest … 3'-0" |
| VA-0003 | `bedrooms` | called ambiguous | 1 from “1” | ambiguous: conflicting: “2” and “1” | p. 1: The main residence has 2 sleeping rooms and is 19 ft tall. / p. 1: Sleeping rooms in the backyard home: 1. |
| VA-0003 | `covered_sqft` | called ambiguous | 1648.0 from “1,648 sf” | ambiguous: conflicting: “1,648 sf” and “8940 sf” | p. 1: Seen from above, buildings take up 1,648 sf of the ground. / p. 1: The land we own covers 8940 sf. |
| VA-0003 | `front_setback_ft` | called ambiguous | 92.0 from “92 feet” | ambiguous: ambiguous: “92 feet” | p. 1: Between the backyard home and the street boundary there is 92 feet. |
| VA-0003 | `side_setback_narrowest_ft` | called ambiguous | 7.5 from “7.5 feet” | ambiguous: ambiguous: “7.5 feet” | p. 1: The closest corner comes within 7.5 feet of the side boundary. |
| VA-0004 | `lot_sqft` | called ambiguous | 7560.0 from “7560 ft²” | ambiguous: conflicting: “1561 SF” and “7560 ft²” | p. 1: Roofed area on the lot … 1561 SF / p. 1: Land area … 7560 ft² |
| VA-0004 | `covered_sqft` | called ambiguous | 1561.0 from “1561 SF” | ambiguous: ambiguous: “1,430 square feet” | p. 1: Floor space, every building … 1,430 square feet |
| VA-0005 | `covered_sqft` | called ambiguous | 2040.0 from “2,040 SF” | ambiguous: conflicting: “2,040 SF” and “0.098 acre” | p. 1: Seen from above, buildings take up 2,040 SF of the ground. / p. 1: The land we own covers 0.098 acre. |
| VA-0007 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “5” and “3” | p. 1: Sleeping rooms in the backyard home: 2. / p. 1: The main residence has 5 sleeping rooms and is 17 ft tall. / p. 1: Main residence: sleeping rooms: 3. |
| VA-0007 | `covered_sqft` | called ambiguous | 1187.0 from “1,187 square feet” | ambiguous: conflicting: “2,998 sf” and “1,187 square feet” and “1160 SF” | p. 1: The land we own covers 2,998 sf. / p. 1: Seen from above, buildings take up 1,187 square feet of the ground. / p. 1: Taking every building and every floor, we reach 1160 SF. |
| VA-0007 | `front_setback_ft` | called ambiguous | 32.5 from “32'-6"” | ambiguous: ambiguous: “32'-6"” | p. 1: Between the backyard home and the street boundary there is 32'-6". |
| VA-0007 | `side_setback_narrowest_ft` | called ambiguous | 7.0 from “7.0 ft” | ambiguous: ambiguous: “7.0 ft” | p. 1: The closest corner comes within 7.0 ft of the side boundary. |
| VA-0009 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “4” | p. 1: Sleeping rooms in the backyard home: 2. / p. 1: The main residence has 4 sleeping rooms and is 16 ft tall. |
| VA-0009 | `covered_sqft` | called ambiguous | 2203.0 from “2203 sq. ft.” | ambiguous: conflicting: “6,750 SF” and “2203 sq. ft.” | p. 1: The land we own covers 6,750 SF. / p. 1: Seen from above, buildings take up 2203 sq. ft. of the ground. |
| VA-0009 | `front_setback_ft` | called ambiguous | 57.0 from “57'” | ambiguous: ambiguous: “57'” | p. 1: Between the backyard home and the street boundary there is 57'. / p. 2: Between the backyard home and the street boundary there is 57'. |
| VA-0009 | `side_setback_narrowest_ft` | called ambiguous | 7.5 from “7 ft 6 in” | ambiguous: ambiguous: “7 ft 6 in” | p. 1: The closest corner comes within 7 ft 6 in of the side boundary. |
| VA-0011 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “6” | p. 2: Sleeping rooms in the backyard home: 2. / p. 2: Main residence: sleeping rooms: 6. |
| VA-0011 | `covered_sqft` | called ambiguous | 2363.0 from “2,363 sq. ft.” | ambiguous: conflicting: “2,363 sq. ft.” and “2,672 sq. ft.” | p. 2: Seen from above, buildings take up 2,363 sq. ft. of the ground. / p. 2: Taking every building and every floor, we reach 2,672 sq. ft. |
| VA-0011 | `front_setback_ft` | called ambiguous | 53.0 from “53.0 ft” | ambiguous: ambiguous: “53.0 ft” | p. 2: Between the backyard home and the street boundary there is 53.0 ft. |
| VA-0011 | `side_setback_narrowest_ft` | called ambiguous | 3.0 from “3.0 ft” | ambiguous: ambiguous: “3.0 ft” | p. 2: The closest corner comes within 3.0 ft of the side boundary. |
| VA-0012 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “4” | p. 2: Sleeping rooms, backyard home … 2 / p. 2: The main residence has 4 sleeping rooms and is 17 ft tall. |
| VA-0012 | `side_setback_average_ft` | called ambiguous | 3.5 from “3.5 feet” | ambiguous: ambiguous: “3.5 feet” | p. 2: Side boundary, typical distance … 3.5 feet |
| VA-0013 | `bedrooms` | called ambiguous | 3 from “3” | ambiguous: conflicting: “6” and “3” and “4” | p. 2: The main residence has 6 sleeping rooms and is 33 ft tall. / p. 2: Sleeping rooms in the backyard home: 3. / p. 2: Main residence: sleeping rooms: 4. |
| VA-0013 | `covered_sqft` | called ambiguous | 1709.0 from “1,709 square feet” and “1709 square feet” | ambiguous: conflicting: “1,709 square feet” and “0.071 acre” and “3,308 sf” and “1709 square feet” | p. 2: Seen from above, buildings take up 1,709 square feet of the ground. / p. 2: The land we own covers 0.071 acre. / p. 2: Taking every building and every floor, we reach 3,308 sf. / p. 3: Seen from above, buildings take up 1709 square feet of the ground. |
| VA-0013 | `front_setback_ft` | called ambiguous | 92.0 from “92.0 ft” | ambiguous: ambiguous: “92.0 ft” | p. 2: Between the backyard home and the street boundary there is 92.0 ft. |
| VA-0013 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2'” | ambiguous: ambiguous: “2'” | p. 2: The closest corner comes within 2' of the side boundary. |
| VA-0015 | `covered_sqft` | called ambiguous | 2619.0 from “2,619 sf” | ambiguous: conflicting: “4175 ft²” and “2,619 sf” and “4,024 ft²” | p. 1: The land we own covers 4175 ft². / p. 1: Seen from above, buildings take up 2,619 sf of the ground. / p. 1: Taking every building and every floor, we reach 4,024 ft². |
| VA-0015 | `front_setback_ft` | called ambiguous | 16.0 from “192 inches” | ambiguous: ambiguous: “192 inches” | p. 1: Between the backyard home and the street boundary there is 192 inches. |
| VA-0015 | `side_setback_narrowest_ft` | called ambiguous | 6.0 from “6.0 ft” | ambiguous: ambiguous: “6.0 ft” | p. 1: The closest corner comes within 6.0 ft of the side boundary. |
| VA-0016 | `total_floor_sqft` | called ambiguous | 2816.0 from “2,816 ft²” | ambiguous: ambiguous: “2,816 ft²” | p. 1: All floors, all buildings … 2,816 ft² |
| VA-0016 | `building_gap_ft` | called ambiguous | 14.0 from “14'” | ambiguous: ambiguous: “6 feet” | p. 1: Distance to boundary … 6 feet |
| VA-0017 | `covered_sqft` | called ambiguous | 2663.0 from “2,663 square feet” | ambiguous: conflicting: “6,120 SF” and “2,663 square feet” and “about 4534 sq. ft.” | p. 1: The land we own covers 6,120 SF. / p. 1: Seen from above, buildings take up 2,663 square feet of the ground. / p. 1: Taking every building and every floor, we reach about 4534 sq. ft. |
| VA-0017 | `front_setback_ft` | called ambiguous | 46.0 from “46'-0"” | ambiguous: ambiguous: “46'-0"” | p. 1: Between the backyard home and the street boundary there is 46'-0". |
| VA-0017 | `side_setback_narrowest_ft` | called ambiguous | 6.0 from “6'-0"” | ambiguous: ambiguous: “6'-0"” | p. 1: The closest corner comes within 6'-0" of the side boundary. |
| VA-0019 | `bedrooms` | called ambiguous | 3 from “3” | ambiguous: conflicting: “3” and “5” | p. 1: Sleeping rooms in the backyard home: 3. / p. 1: Main residence: sleeping rooms: 5. |
| VA-0019 | `covered_sqft` | called ambiguous | 1426.0 from “1,426 sf” | ambiguous: conflicting: “3344 ft²” and “1,426 sf” | p. 1: The land we own covers 3344 ft². / p. 1: Seen from above, buildings take up 1,426 sf of the ground. |
| VA-0019 | `front_setback_ft` | called ambiguous | 43.0 to 46.0 from “43' to 46'” | ambiguous: ambiguous: “43' to 46'” | p. 1: Between the backyard home and the street boundary there is 43' to 46'. |
| VA-0019 | `side_setback_narrowest_ft` | called ambiguous | 0.0 from “0 ft” | ambiguous: ambiguous: “0 ft” | p. 1: The closest corner comes within 0 ft of the side boundary. |
| VA-0020 | `covered_sqft` | called ambiguous | 1438.0 from “1438 square feet” | ambiguous: ambiguous: “1,372 sq. ft.” | p. 2: Floor space, every building … 1,372 sq. ft. |
| VA-0020 | `side_setback_narrowest_ft` | called ambiguous | 6.0 from “6'-0"” | ambiguous: ambiguous: “6'-0"” | p. 2: Side boundary at nearest … 6'-0" |
| VA-0021 | `bedrooms` | called ambiguous | 1 from “1” | ambiguous: conflicting: “3” and “1” and “4” | p. 1: The main residence has 3 sleeping rooms and is 23 ft tall. / p. 1: Sleeping rooms in the backyard home: 1. / p. 1: Main residence: sleeping rooms: 4. |
| VA-0021 | `covered_sqft` | called ambiguous | 1462.0 from “1,462 sq. ft.” | ambiguous: conflicting: “4,691 SF” and “1,462 sq. ft.” and “1,276 square feet” | p. 1: The land we own covers 4,691 SF. / p. 1: Seen from above, buildings take up 1,462 sq. ft. of the ground. / p. 1: Taking every building and every floor, we reach 1,276 square feet. |
| VA-0021 | `front_setback_ft` | called ambiguous | 76.0 from “76 ft” | ambiguous: ambiguous: “76 ft” | p. 1: Between the backyard home and the street boundary there is 76 ft. |
| VA-0021 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2 feet” | ambiguous: ambiguous: “2 feet” | p. 1: The closest corner comes within 2 feet of the side boundary. |
| VA-0022 | `total_floor_sqft` | called ambiguous | 1716.0 from “1,716 ft²” | ambiguous: ambiguous: “1,716 ft²” | p. 1: All floors, all buildings … 1,716 ft² |
| VA-0022 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2'” | ambiguous: ambiguous: “2'” | p. 1: Side boundary at nearest … 2' |
| VA-0023 | `front_setback_ft` | called ambiguous | 20.0 from “20 feet” | ambiguous: ambiguous: “20 feet” | p. 1: Between the backyard home and the street boundary there is 20 feet. |
| VA-0023 | `side_setback_narrowest_ft` | called ambiguous | 0.5 from “0.5 feet” | ambiguous: ambiguous: “0.5 feet” | p. 1: The closest corner comes within 0.5 feet of the side boundary. |
| VA-0024 | `side_setback_average_ft` | called ambiguous | 8.5 from “8.5 ft” | ambiguous: ambiguous: “8.5 ft” | p. 1: Side boundary, typical distance … 8.5 ft |
| VA-0025 | `total_floor_sqft` | called ambiguous | 1096.0 from “1096 sf” | ambiguous: ambiguous: “1096 sf” | p. 1: Taking every buidling and every floor, we reach 1096 sf. |
| VA-0025 | `covered_sqft` | called ambiguous | 1411.0 from “1,411 sf” | ambiguous: conflicting: “1,411 sf” and “7155 sf” | p. 1: Seen from above, buildings take up 1,411 sf of the ground. / p. 1: The land we own covers 7155 sf. |
| VA-0025 | `front_setback_ft` | called ambiguous | 59.0 from “59'” | ambiguous: ambiguous: “59'” | p. 1: Between the backyard home and the street boundary there is 59'. |
| VA-0025 | `side_setback_narrowest_ft` | called ambiguous | 8.5 from “8.5'” | ambiguous: ambiguous: “8.5'” | p. 1: The closest corner comes within 8.5' of the side boundary. |
| VA-0026 | `lot_sqft` | called ambiguous | 4165.0 from “4,165 sf” | ambiguous: conflicting: “4,165 sf” and “1749 ft²” | p. 1: Land area … 4,165 sf / p. 1: Roofed area on the lot … 1749 ft² |
| VA-0026 | `covered_sqft` | called ambiguous | 1749.0 from “1749 ft²” | ambiguous: ambiguous: “1,894 SF” | p. 1: Floor space, every building … 1,894 SF |
| VA-0026 | `side_setback_narrowest_ft` | called ambiguous | 1.0 from “1'-0"” | ambiguous: ambiguous: “1'-0"” | p. 1: Side boundary at nearest … 1'-0" |
| VA-0027 | `bedrooms` | called ambiguous | 3 from “3” | ambiguous: conflicting: “6” and “3” | p. 2: The main residence has 6 sleeping rooms and is 35 ft tall. / p. 2: Sleeping rooms in the backyard home: 3. |
| VA-0028 | `side_setback_narrowest_ft` | called ambiguous | 6.0 from “6 ft” | ambiguous: ambiguous: “6 ft” | p. 1: Side boundary at nearest … 6 ft |
| VA-0029 | `bedrooms` | called ambiguous | 3 from “3” | ambiguous: conflicting: “3” and “2” and “6” | p. 1: Sleeping rooms in the backyard home: 3. / p. 1: The main residence has 2 sleeping rooms and is 24 ft tall. / p. 1: The main residence has 6 sleeping rooms and is 26 ft tall. |
| VA-0029 | `covered_sqft` | called ambiguous | 2447.0 from “2447 SF” | ambiguous: conflicting: “2447 SF” and “7860 square feet” and “3,977 sf” | p. 1: Seen from above, buildings take up 2447 SF of the ground. / p. 1: The land we own covers 7860 square feet. / p. 1: Taking every building and every floor, we reach 3,977 sf. |
| VA-0029 | `front_setback_ft` | called ambiguous | 39.5 from “39.5'” | ambiguous: ambiguous: “39.5'” | p. 1: Between the backyard home and the street boundary there is 39.5'. |
| VA-0029 | `side_setback_narrowest_ft` | called ambiguous | 0.0 from “0.0 ft” | ambiguous: ambiguous: “0.0 ft” | p. 1: The closest corner comes within 0.0 ft of the side boundary. |
| VA-0030 | `total_floor_sqft` | called ambiguous | 2426.0 from “2426 sf” | ambiguous: ambiguous: “2426 sf” | p. 2: All floors, all buildings … 2426 sf |
| VA-0031 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: conflicting: “5” and “2” | p. 2: The main residence has 5 sleeping rooms and is 29 ft tall. / p. 2: Sleeping rooms in the backyard home: 2. |
| VA-0031 | `covered_sqft` | called ambiguous | 1931.0 from “1,931 sf” | ambiguous: conflicting: “1,931 sf” and “3,390 sf” and “2872 SF” | p. 2: Seen from above, buildings take up 1,931 sf of the ground. / p. 2: The land we own covers 3,390 sf. / p. 2: Taking every building and every floor, we reach 2872 SF. |
| VA-0031 | `front_setback_ft` | called ambiguous | 52.0 from “52'-0"” | ambiguous: ambiguous: “52'-0"” | p. 2: Between the backyard home and the street boundary there is 52'-0". |
| VA-0031 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “8.0 ft” | ambiguous: ambiguous: “8.0 ft” | p. 2: The closest corner comes within 8.0 ft of the side boundary. |
| VA-0032 | `lot_sqft` | called ambiguous | 9300.0 from “9,300 sf” | ambiguous: conflicting: “2,507 ft²” and “9,300 sf” | p. 2: Roofed area on the lot … 2,507 ft² / p. 2: Land area … 9,300 sf |
| VA-0032 | `total_floor_sqft` | called ambiguous | 4188.0 from “4,188 sq. ft.” | ambiguous: ambiguous: “4,188 sq. ft.” | p. 2: All floors, all buildings … 4,188 sq. ft. |
| VA-0032 | `covered_sqft` | called ambiguous | 2507.0 from “2,507 ft²” | ambiguous: ambiguous: “4,188 sq. ft.” | p. 2: All floors, all buildings … 4,188 sq. ft. |
| VA-0033 | `total_floor_sqft` | called ambiguous | 2668.0 from “2668 sf” | ambiguous: ambiguous: “2668 sf” | p. 1: Taking every buliding and every floor, we reach 2668 sf. |
| VA-0033 | `covered_sqft` | called ambiguous | 2724.0 from “2,724 sf” | ambiguous: conflicting: “5080 sq. ft.” and “2,724 sf” | p. 1: The land we own covers 5080 sq. ft. / p. 1: Seen from above, buildings take up 2,724 sf of the ground. |
| VA-0033 | `front_setback_ft` | called ambiguous | 23.5 from “282 in.” | ambiguous: ambiguous: “282 in” | p. 1: Between the backyard home and the street boundary there is 282 in. |
| VA-0033 | `side_setback_narrowest_ft` | called ambiguous | 7.5 from “7.5 ft” | ambiguous: ambiguous: “7.5 ft” | p. 1: The closest corner comes within 7.5 ft of the side boundary. |
| VA-0035 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “6” and “4” | p. 1: The main residence has 2 sleeping rooms and is 29 ft tall. / p. 1: Sleeping rooms in the backyard home: 2. / p. 1: Main residence: sleeping rooms: 6. / p. 1: The main residence has 4 sleeping rooms and is 19 ft tall. |
| VA-0035 | `covered_sqft` | called ambiguous | 1978.0 from “1,978 square feet” | ambiguous: conflicting: “1,978 square feet” and “3,120 sf” and “2,552 ft²” | p. 1: Seen from above, buildings take up 1,978 square feet of the ground. / p. 1: The land we own covers 3,120 sf. / p. 1: Taking every building and every floor, we reach 2,552 ft². |
| VA-0035 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “8 ft” | ambiguous: ambiguous: “8 ft” | p. 1: The closest corner comes within 8 ft of the side boundary. |
| VA-0036 | `lot_sqft` | called ambiguous | 3960.0 from “3960 ft²” | ambiguous: conflicting: “3960 ft²” and “1819 square feet” | p. 1: Land area … 3960 ft² / p. 1: Roofed area on the lot … 1819 square feet |
| VA-0036 | `covered_sqft` | called ambiguous | 1819.0 from “1819 square feet” | ambiguous: ambiguous: “2,772 sq. ft.” | p. 1: Floor space, every building … 2,772 sq. ft. |
| VA-0036 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2.0 ft” | ambiguous: ambiguous: “2.0 ft” | p. 1: Side boundary at nearest … 2.0 ft |
| VA-0037 | `front_setback_ft` | called ambiguous | 48.0 from “48 feet” | ambiguous: ambiguous: “48 feet” | p. 1: Between the backyard home and the street boundary there is 48 feet. |
| VA-0037 | `side_setback_narrowest_ft` | called ambiguous | 0.5 from “0.5 ft” | ambiguous: ambiguous: “0.5 ft” | p. 1: The closest corner comes within 0.5 ft of the side boundary. |
| VA-0038 | `lot_sqft` | called ambiguous | 5524.0 from “5,524 sf” | ambiguous: conflicting: “1,981 SF” and “5,524 sf” | p. 2: Roofed area on the lot … 1,981 SF / p. 2: Land area … 5,524 sf |
| VA-0038 | `covered_sqft` | called ambiguous | 1981.0 from “1,981 SF” | ambiguous: ambiguous: “2,179 square feet” | p. 2: Floor space, every building … 2,179 square feet |
| VA-0038 | `side_setback_average_ft` | called ambiguous | 9.0 from “9'” | ambiguous: ambiguous: “9'” and “7'-0"” | p. 2: Side boundary, typical distance … 9' / p. 2: Side boundary at nearest … 7'-0" |
| VA-0038 | `side_setback_narrowest_ft` | called ambiguous | 7.0 from “7'-0"” | ambiguous: ambiguous: “9'” and “7'-0"” | p. 2: Side boundary, typical distance … 9' / p. 2: Side boundary at nearest … 7'-0" |
| VA-0039 | `covered_sqft` | called ambiguous | 2149.0 from “2149 square feet” | ambiguous: conflicting: “6,480 to 6,540 square feet” and “2149 square feet” and “1,818 sq. ft.” | p. 1: The land we own covers 6,480 to 6,540 square feet. / p. 1: Seen from above, buildings take up 2149 square feet of the ground. / p. 1: Taking every building and every floor, we reach 1,818 sq. ft. |
| VA-0039 | `front_setback_ft` | called ambiguous | 37.0 from “37'-0"” | ambiguous: ambiguous: “37'-0"” | p. 1: Between the backyard home and the street boundary there is 37'-0". |
| VA-0039 | `side_setback_narrowest_ft` | called ambiguous | 0.0 from “0 ft” | ambiguous: ambiguous: “0 ft” | p. 1: The closest corner comes within 0 ft of the side boundary. |
| VA-0040 | `total_floor_sqft` | called ambiguous | 900.0 from “900 sq. ft.” | ambiguous: ambiguous: “900 sq. ft.” | p. 1: All floors, all buildings … 900 sq. ft. |
| VA-0041 | `covered_sqft` | called ambiguous | 1120.0 from “1120 sf” | ambiguous: conflicting: “8160 sf” and “1120 sf” and “1002 square feet” | p. 2: The land we own covers 8160 sf. / p. 2: Seen from above, buildings take up 1120 sf of the ground. / p. 2: Taking every building and every floor, we reach 1002 square feet. |
| VA-0041 | `front_setback_ft` | called ambiguous | 43.0 from “43.0 ft” | ambiguous: ambiguous: “43.0 ft” | p. 2: Between the backyard home and the street boundary there is 43.0 ft. |
| VA-0041 | `side_setback_narrowest_ft` | called ambiguous | 2.5 from “2.5 feet” | ambiguous: ambiguous: “2.5 feet” | p. 2: The closest corner comes within 2.5 feet of the side boundary. |
| VA-0042 | `side_setback_average_ft` | called ambiguous | 9.0 from “9'-0"” | ambiguous: ambiguous: “9 ft” and “9'-0"” | p. 1: Side boundary at nearest … 9 ft / p. 1: Side boundary, typical distance … 9'-0" |
| VA-0042 | `side_setback_narrowest_ft` | called ambiguous | 9.0 from “9 ft” | ambiguous: ambiguous: “9 ft” and “9'-0"” | p. 1: Side boundary at nearest … 9 ft / p. 1: Side boundary, typical distance … 9'-0" |
| VA-0043 | `covered_sqft` | called ambiguous | 1472.0 from “1,472 ft²” | ambiguous: conflicting: “1,472 ft²” and “0.150 acres” and “1,439 ft²” | p. 1: Seen from above, buildings take up 1,472 ft² of the ground. / p. 1: The land we own covers 0.150 acres. / p. 1: Taking every building and every floor, we reach 1,439 ft². |
| VA-0043 | `front_setback_ft` | called ambiguous | 59.0 from “59 ft” and “59 feet” | ambiguous: ambiguous: “59 ft” and “59 feet” | p. 1: Between the backyard home and the street boundary there is 59 ft. / p. 2: Between the backyard home and the street boundary there is 59 feet. |
| VA-0043 | `side_setback_narrowest_ft` | called ambiguous | 3.5 from “3.5 feet” | ambiguous: ambiguous: “3.5 feet” | p. 1: The closest corner comes within 3.5 feet of the side boundary. |
| VA-0044 | `lot_sqft` | called ambiguous | 6000.0 from “6000 sq. ft.” | ambiguous: conflicting: “6000 sq. ft.” and “1,639 square feet” | p. 2: Area of parcel … 6000 sq. ft. / p. 2: Roofed area on the lot … 1,639 square feet |
| VA-0044 | `bedrooms` | called ambiguous | 3 from “3” | ambiguous: conflicting: “5” and “3” | p. 1: The main residence has 5 sleeping rooms and is 19 ft tall. / p. 2: Backyard home: bedrooms … 3 |
| VA-0044 | `total_floor_sqft` | called ambiguous | 1516.0 from “1516 sf” | ambiguous: ambiguous: “1516 sf” | p. 2: All floors, all buildings … 1516 sf |
| VA-0044 | `covered_sqft` | called ambiguous | 1639.0 from “1,639 square feet” | ambiguous: ambiguous: “1516 sf” | p. 2: All floors, all buildings … 1516 sf |
| VA-0046 | `total_floor_sqft` | called ambiguous | 2346.0 from “2346 square feet” | ambiguous: ambiguous: “2346 square feet” | p. 1: All floors, all buildings … 2346 square feet |
| VA-0046 | `side_setback_narrowest_ft` | called ambiguous | 2.5 from “2.5 feet” | ambiguous: ambiguous: “2.5 feet” | p. 1: Side boundary at nearest … 2.5 feet |
| VA-0047 | `front_setback_ft` | called ambiguous | 38.0 from “38'” | ambiguous: ambiguous: “38'” | p. 1: Between the backyard home and the street boundary there is 38'. |
| VA-0047 | `side_setback_narrowest_ft` | called ambiguous | 1.5 from “1.5'” | ambiguous: ambiguous: “1.5'” | p. 1: The closest corner comes within 1.5' of the side boundary. |
| VA-0049 | `covered_sqft` | called ambiguous | 2345.0 from “2,345 ft²” | ambiguous: conflicting: “5085 sf” and “2,345 ft²” and “2,240 sf” and “5,085 sf” | p. 2: The land we own covers 5085 sf. / p. 2: Seen from above, buildings take up 2,345 ft² of the ground. / p. 2: Taking every building and every floor, we reach 2,240 sf. / p. 3: The land we own covers 5,085 sf. |
| VA-0049 | `front_setback_ft` | called ambiguous | 21.0 from “21.0 ft” | ambiguous: ambiguous: “21.0 ft” | p. 2: Between the backyard home and the street boundary there is 21.0 ft. |
| VA-0049 | `side_setback_narrowest_ft` | called ambiguous | 4.0 from “4.0 ft” | ambiguous: ambiguous: “4.0 ft” | p. 2: The closest corner comes within 4.0 ft of the side boundary. |
| VA-0050 | `bedrooms` | called ambiguous | 0 from “0” | ambiguous: conflicting: “0” and “3” | p. 1: Backyard home: bedrooms … 0 / p. 1: Main residence: sleeping rooms … 3 |
| VA-0050 | `total_floor_sqft` | called ambiguous | 1543.0 from “1543 ft²” | ambiguous: ambiguous: “1543 ft²” | p. 1: All floors, all buildings … 1543 ft² |
| VA-0051 | `bedrooms` | called ambiguous | 1 from “1” | ambiguous: conflicting: “2” and “1” and “5” | p. 1: The main residence has 2 sleeping rooms and is 25 ft tall. / p. 1: Sleeping rooms in the backyard home: 1. / p. 1: The main residence has 5 sleeping rooms and is 27 ft tall. |
| VA-0051 | `covered_sqft` | called ambiguous | 1736.0 from “1736 square feet” | ambiguous: conflicting: “7,020 SF” and “1736 square feet” and “2,765 square feet” | p. 1: The land we own covers 7,020 SF. / p. 1: Seen from above, buildings take up 1736 square feet of the ground. / p. 1: Taking every building and every floor, we reach 2,765 square feet. |
| VA-0051 | `front_setback_ft` | called ambiguous | 62.0 from “62 feet” | ambiguous: ambiguous: “62 feet” | p. 1: Between the backyard home and the street boundary there is 62 feet. |
| VA-0051 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “8'” | ambiguous: ambiguous: “8'” | p. 1: The closest corner comes within 8' of the side boundary. |
| VA-0052 | `bedrooms` | called ambiguous | 0 from “0” | ambiguous: conflicting: “0” and “3” | p. 1: Backyard home: bedrooms … 0 / p. 1: Main residence: sleeping rooms … 3 / p. 1: The main residence has 3 sleeping rooms and is 24 ft tall. |
| VA-0052 | `total_floor_sqft` | called ambiguous | 3660.0 to 3680.0 from “3,660 to 3,680 sq. ft.” | ambiguous: ambiguous: “3,660 to 3,680 sq. ft.” | p. 1: All floors, all buildings … 3,660 to 3,680 sq. ft. |
| VA-0052 | `side_setback_average_ft` | called ambiguous | 7.0 from “7 ft” | ambiguous: ambiguous: “7 ft” | p. 1: Side boundary, typical distance … 7 ft |
| VA-0053 | `bedrooms` | called ambiguous | 0 from “0” | ambiguous: conflicting: “0” and “5” and “2” | p. 1: Sleeping rooms in the backyard home: 0. / p. 1: Main residence: sleeping rooms: 5. / p. 1: The main residence has 2 sleeping rooms and is 25 ft tall. |
| VA-0053 | `covered_sqft` | called ambiguous | 1837.0 from “1,837 SF” | ambiguous: conflicting: “5,920 sq. ft.” and “1,837 SF” and “roughly 1,599 square feet” | p. 1: The land we own covers 5,920 sq. ft. / p. 1: Seen from above, buildings take up 1,837 SF of the ground. / p. 1: Taking every building and every floor, we reach roughly 1,599 square feet. |
| VA-0053 | `front_setback_ft` | called ambiguous | 24.0 from “24 ft” | ambiguous: ambiguous: “24 ft” | p. 1: Between the backyard home and the street boundary there is 24 ft. |
| VA-0053 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “96 in” | ambiguous: ambiguous: “96 in” | p. 1: The closest corner comes within 96 in of the side boundary. |
| VA-0054 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “4” | p. 1: Sleeping rooms, backyard home … 2 / p. 1: Main residence: sleeping rooms … 4 |
| VA-0054 | `side_setback_narrowest_ft` | called ambiguous | 1.0 from “1 feet” | ambiguous: ambiguous: “1 feet” | p. 1: Side boundary at nearest … 1 feet |
| VA-0055 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: conflicting: “3” and “2” | p. 1: The main residence has 3 sleeping rooms and is 23 ft tall. / p. 1: Sleeping rooms in the backyard home: 2. / p. 1: The main residence has 3 sleeping rooms and is 30 ft tall. |
| VA-0055 | `front_setback_ft` | called ambiguous | 72.0 from “72.0 ft” | ambiguous: ambiguous: “72.0 ft” | p. 1: Between the backyard home and the street boundary there is 72.0 ft. |
| VA-0056 | `lot_sqft` | called ambiguous | 5150.0 from “5,150 sf” | ambiguous: conflicting: “5,150 sf” and “1639 ft²” | p. 1: Land area … 5,150 sf / p. 1: Roofed area on the lot … 1639 ft² |
| VA-0056 | `total_floor_sqft` | called ambiguous | 1986.0 from “1,986 SF” | ambiguous: ambiguous: “1,986 SF” | p. 1: All floors, all buildings … 1,986 SF |
| VA-0056 | `covered_sqft` | called ambiguous | 1639.0 from “1639 ft²” | ambiguous: ambiguous: “1,986 SF” | p. 1: All floors, all buildings … 1,986 SF |
| VA-0056 | `side_setback_narrowest_ft` | called ambiguous | 7.0 from “7'-0"” | ambiguous: ambiguous: “7'-0"” | p. 1: Side boundary at nearest … 7'-0" |
| VA-0057 | `bedrooms` | called ambiguous | 4 from “4” | ambiguous: conflicting: “4” and “5” | p. 1: Sleeping rooms in the backyard home: 4. / p. 1: Main residence: sleeping rooms: 5. |
| VA-0057 | `covered_sqft` | called ambiguous | 1628.0 from “1,628 square feet” | ambiguous: conflicting: “3,953 SF” and “1,628 square feet” and “3,100 ft²” | p. 1: The land we own covers 3,953 SF. / p. 1: Seen from above, buildings take up 1,628 square feet of the ground. / p. 1: Taking every building and every floor, we reach 3,100 ft². |
| VA-0057 | `front_setback_ft` | called ambiguous | 49.0 from “49 ft” | ambiguous: ambiguous: “49 ft” | p. 1: Between the backyard home and the street boundary there is 49 ft. |
| VA-0058 | `total_floor_sqft` | called ambiguous | 2568.0 from “2,568 ft²” | ambiguous: ambiguous: “2,568 ft²” | p. 1: All floors, all buildings … 2,568 ft² |
| VA-0058 | `side_setback_average_ft` | called ambiguous | 9.0 from “9'” | ambiguous: ambiguous: “9'” | p. 1: Side boundary, typical distance … 9' |
| VA-0059 | `bedrooms` | called ambiguous | 1 from “1” | ambiguous: conflicting: “3” and “1” and “5” and “2” | p. 1: The main residence has 3 sleeping rooms and is 18 ft tall. / p. 1: Sleeping rooms in the backyard home: 1. / p. 1: Main residence: sleeping rooms: 5. / p. 1: The main residence has 2 sleeping rooms and is 30 ft tall. |
| VA-0059 | `covered_sqft` | called ambiguous | 1502.0 from “1,502 square feet” | ambiguous: conflicting: “6100 SF” and “1,502 square feet” and “2,238 SF” | p. 1: The land we own covers 6100 SF. / p. 1: Seen from above, buildings take up 1,502 square feet of the ground. / p. 1: Taking every building and every floor, we reach 2,238 SF. |
| VA-0059 | `front_setback_ft` | called ambiguous | 57.0 from “57'” | ambiguous: ambiguous: “57'” | p. 1: Between the backyard home and the street boundary there is 57'. |
| VA-0059 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “8 feet” | ambiguous: ambiguous: “8 feet” | p. 1: The closest corner comes within 8 feet of the side boundary. |
| VA-0061 | `bedrooms` | called ambiguous | 4 from “4” | ambiguous: conflicting: “4” and “5” | p. 2: Sleeping rooms in the backyard home: 4. / p. 2: Main residence: sleeping rooms: 5. |
| VA-0061 | `covered_sqft` | called ambiguous | 2223.0 from “roughly 2223 sq. ft.” | ambiguous: conflicting: “4,850 sf” and “roughly 2223 sq. ft.” and “2048 sf” | p. 2: The land we own covers 4,850 sf. / p. 2: Seen from above, buildings take up roughly 2223 sq. ft. of the ground. / p. 2: Taking every building and every floor, we reach 2048 sf. |
| VA-0061 | `front_setback_ft` | called ambiguous | 72.0 from “72'” | ambiguous: ambiguous: “72'” | p. 2: Between the backyard home and the street boundary there is 72'. |
| VA-0061 | `side_setback_narrowest_ft` | called ambiguous | 0.0 from “0'” | ambiguous: ambiguous: “0'” | p. 2: The closest corner comes within 0' of the side boundary. |
| VA-0062 | `side_setback_average_ft` | called ambiguous | 2.0 from “2'” | ambiguous: ambiguous: “2'” | p. 1: Side boundary at nearest … 2' / p. 1: Side boundary, typical distance … 2' |
| VA-0062 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2'” | ambiguous: ambiguous: “2'” | p. 1: Side boundary at nearest … 2' / p. 1: Side boundary, typical distance … 2' |
| VA-0063 | `covered_sqft` | called ambiguous | 2327.0 from “~2,327 sq. ft.” | ambiguous: conflicting: “5,727 ft²” and “2550 SF” | p. 1: The land we own covers 5,727 ft². / p. 1: Taking every building and every floor, we reach 2550 SF. |
| VA-0063 | `front_setback_ft` | called ambiguous | 35.0 from “35.0 ft” | ambiguous: ambiguous: “35.0 ft” | p. 1: Between the backyard home and the street boundary there is 35.0 ft. |
| VA-0064 | `lot_sqft` | called ambiguous | 11310.0 from “11,310 ft²” | ambiguous: conflicting: “11,310 ft²” and “1,636 square feet” | p. 1: Area of parcel … 11,310 ft² / p. 1: Roofed area on the lot … 1,636 square feet |
| VA-0064 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “4” | p. 1: Sleeping rooms, backyard home … 2 / p. 1: The main residence has 4 sleeping rooms and is 29 ft tall. |
| VA-0064 | `total_floor_sqft` | called ambiguous | 1599.0 from “1,599 square feet” | ambiguous: ambiguous: “1,599 square feet” | p. 1: All floors, all buildings … 1,599 square feet |
| VA-0064 | `covered_sqft` | called ambiguous | 1636.0 from “1,636 square feet” | ambiguous: ambiguous: “1,599 square feet” | p. 1: All floors, all buildings … 1,599 square feet |
| VA-0064 | `side_setback_average_ft` | called ambiguous | 1.5 from “1.5 ft” | ambiguous: ambiguous: “1.5 ft” | p. 1: Side boundary, typical distance … 1.5 ft |
| VA-0065 | `covered_sqft` | called ambiguous | 2116.0 from “2116 sf” and “2,116 SF” | ambiguous: conflicting: “2116 sf” and “1,963 sf” and “2,116 SF” | p. 1: Seen from above, buildings take up 2116 sf of the ground. / p. 1: Taking every building and every floor, we reach 1,963 sf. / p. 2: Seen from above, buildings take up 2,116 SF of the ground. |
| VA-0065 | `front_setback_ft` | called ambiguous | 10.5 to 11.5 from “10.5 to 11.5 ft” | ambiguous: ambiguous: “10.5 to 11.5 ft” | p. 1: Between the backyard home and the street boundary there is 10.5 to 11.5 ft. |
| VA-0065 | `side_setback_narrowest_ft` | called ambiguous | 9.0 from “9 feet” | ambiguous: ambiguous: “9 feet” | p. 1: The closest corner comes within 9 feet of the side boundary. |
| VA-0066 | `total_floor_sqft` | called ambiguous | 1669.0 from “1,669 SF” | ambiguous: ambiguous: “1,669 SF” | p. 1: All floors, all buildings … 1,669 SF |
| VA-0066 | `side_setback_narrowest_ft` | called ambiguous | 4.0 from “4 ft” | ambiguous: ambiguous: “4 ft” | p. 1: Side boundary at nearest … 4 ft |
| VA-0067 | `covered_sqft` | called ambiguous | 2161.0 from “2161 ft²” | ambiguous: conflicting: “2750 sq. ft.” and “2161 ft²” and “3,711 sf” | p. 1: The land we own covers 2750 sq. ft. / p. 1: Seen from above, buildings take up 2161 ft² of the ground. / p. 1: Taking every building and every floor, we reach 3,711 sf. |
| VA-0067 | `front_setback_ft` | called ambiguous | 88.5 from “88'-6"” | ambiguous: ambiguous: “88'-6"” | p. 1: Between the backyard home and the street boundary there is 88'-6". |
| VA-0067 | `side_setback_narrowest_ft` | called ambiguous | 9.0 from “9'-0"” | ambiguous: ambiguous: “9'-0"” | p. 1: The closest corner comes within 9'-0" of the side boundary. |
| VA-0068 | `lot_sqft` | called ambiguous | 4680.0 from “4,680 sf” | ambiguous: conflicting: “4,680 sf” and “1813 square feet” | p. 1: Land area … 4,680 sf / p. 1: Roofed area on the lot … 1813 square feet |
| VA-0068 | `side_setback_narrowest_ft` | called ambiguous | 1.5 from “1.5 ft” | ambiguous: ambiguous: “1.5 ft” | p. 1: Side boundary at nearest … 1.5 ft |
| VA-0069 | `bedrooms` | called ambiguous | 1 from “1” | ambiguous: conflicting: “1” and “2” | p. 1: Sleeping rooms in the backyard home: 1. / p. 1: The main residence has 2 sleeping rooms and is 24 ft tall. / p. 1: The main residence has 2 sleeping rooms and is 16 ft tall. |
| VA-0069 | `covered_sqft` | called ambiguous | 2578.0 from “2,578 sf” | ambiguous: conflicting: “3886 ft²” and “2,578 sf” and “3,458 sf” | p. 1: The land we own covers 3886 ft². / p. 1: Seen from above, buildings take up 2,578 sf of the ground. / p. 1: Taking every building and every floor, we reach 3,458 sf. |
| VA-0069 | `front_setback_ft` | called ambiguous | 94.0 from “94'-0"” | ambiguous: ambiguous: “94'-0"” | p. 1: Between the backyard home and the street boundary there is 94'-0". |
| VA-0069 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2'-0"” | ambiguous: ambiguous: “2'-0"” | p. 1: The closest corner comes within 2'-0" of the side boundary. |
| VA-0070 | `bedrooms` | called ambiguous | 1 from “1” | ambiguous: conflicting: “1” and “5” | p. 1: Backyard home: bedrooms … 1 / p. 1: Main residence: sleeping rooms … 5 |
| VA-0071 | `covered_sqft` | called ambiguous | 1744.0 from “1,744 SF” | ambiguous: conflicting: “6525 sf” and “1,744 SF” and “3136 sq. ft.” | p. 1: The land we own covers 6525 sf. / p. 1: Seen from above, buildings take up 1,744 SF of the ground. / p. 1: Taking every building and every floor, we reach 3136 sq. ft. |
| VA-0071 | `front_setback_ft` | called ambiguous | 53.0 from “53 feet” | ambiguous: ambiguous: “53 feet” | p. 1: Between the backyard home and the street boundary there is 53 feet. |
| VA-0071 | `side_setback_narrowest_ft` | called ambiguous | 4.0 from “4'” | ambiguous: ambiguous: “4'” | p. 1: The closest corner comes within 4' of the side boundary. |
| VA-0072 | `lot_sqft` | called ambiguous | 4680.0 from “4,680 sf” | ambiguous: conflicting: “4,680 sf” and “1,765 SF” | p. 2: Land area … 4,680 sf / p. 2: Roofed area on the lot … 1,765 SF |
| VA-0072 | `covered_sqft` | called ambiguous | 1765.0 from “1,765 SF” | ambiguous: ambiguous: “3,152 ft²” | p. 2: Floor space, every building … 3,152 ft² |

And 869 more.
