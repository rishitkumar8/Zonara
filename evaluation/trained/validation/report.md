# Score of “trained model 1” on validation

Made by `python -m evaluation.score --reader trained --split validation`. Do not edit it.
[docs/baseline.md](../../../docs/baseline.md) explains every number.

The unit is one field of one document. All documents are made up.

| Measure | All 200 PDFs | Without failed PDFs |
| --- | --- | --- |
| Right result, all fields | 54.2% (1733/3200) | 57.0% (1732/3040) |
| Same words and value | 52.0% (1458/2806) | 54.5% (1458/2676) |
| Same value after changing units | 52.0% (1458/2806) | 54.5% (1458/2676) |
| Precision | 98.7% (1458/1478) | 98.7% (1458/1478) |
| Recall | 52.0% (1458/2806) | 54.5% (1458/2676) |
| Missing fields recognised | 73.0% (252/345) | 78.8% (252/320) |
| False values | 4.6% (16/345) | 5.0% (16/320) |
| Unclear fields flagged | 46.9% (23/49) | 50.0% (22/44) |
| F1 | 0.681 | 0.702 |
| Said ambiguous | 642 | 642 |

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
| `lot_sqft` | 27.0% (54/200) | 19.9% (35/176) | 19.9% (35/176) | 94.6% (35/37) | 0.329 | 91 missed, 50 called ambiguous, 1 false alarm, 2 chose anyway, 2 unclear not noticed |
| `main_homes` | 69.5% (139/200) | 72.1% (129/179) | 72.1% (129/179) | 93.5% (129/138) | 0.814 | 8 missed, 42 called ambiguous, 8 false value, 2 false alarm, 1 chose anyway |
| `adus` | 54.0% (108/200) | 47.1% (81/172) | 47.1% (81/172) | 100.0% (81/81) | 0.640 | 91 missed, 1 false alarm |
| `bedrooms` | 14.5% (29/200) | 0.0% (0/168) | 0.0% (0/168) | – | 0.000 | 126 missed, 42 called ambiguous, 2 false alarm, 1 unclear not noticed |
| `cottage_sqft` | 91.0% (182/200) | 94.4% (169/179) | 94.4% (169/179) | 100.0% (169/169) | 0.971 | 9 missed, 1 called ambiguous, 5 false alarm, 3 unclear not noticed |
| `total_floor_sqft` | 9.5% (19/200) | 0.0% (0/174) | 0.0% (0/174) | 0.0% (0/1) | 0.000 | 171 missed, 3 called ambiguous, 1 false value, 3 false alarm, 3 unclear not noticed |
| `covered_sqft` | 7.5% (15/200) | 5.0% (9/179) | 5.0% (9/179) | 52.9% (9/17) | 0.092 | 7 missed, 163 called ambiguous, 7 false value, 6 false alarm, 1 chose anyway, 1 unclear not noticed |
| `height_ft` | 10.5% (21/200) | 0.0% (0/178) | 0.0% (0/178) | – | 0.000 | 137 missed, 41 called ambiguous, 1 false alarm |
| `roof_rise_per_12` | 95.5% (191/200) | 95.5% (169/177) | 95.5% (169/177) | 100.0% (169/169) | 0.977 | 8 missed, 1 false alarm |
| `front_setback_ft` | 72.0% (144/200) | 76.1% (134/176) | 76.1% (134/176) | 100.0% (134/134) | 0.865 | 28 missed, 14 called ambiguous, 12 false alarm, 2 unclear not noticed |
| `side_setback_average_ft` | 63.5% (127/200) | 74.1% (120/162) | 74.1% (120/162) | 100.0% (120/120) | 0.851 | 7 missed, 35 called ambiguous, 28 false alarm, 3 unclear not noticed |
| `side_setback_narrowest_ft` | 5.5% (11/200) | 0.0% (0/182) | 0.0% (0/182) | – | 0.000 | 8 missed, 174 called ambiguous, 1 false alarm, 6 unclear not noticed |
| `rear_setback_ft` | 90.5% (181/200) | 94.3% (166/176) | 94.3% (166/176) | 100.0% (166/166) | 0.971 | 10 missed, 9 false alarm |
| `rear_on_alley` | 94.5% (189/200) | 94.4% (168/178) | 94.4% (168/178) | 100.0% (168/168) | 0.971 | 10 missed, 1 unclear not noticed |
| `building_gap_ft` | 66.5% (133/200) | 64.4% (114/177) | 64.4% (114/177) | 100.0% (114/114) | 0.783 | 61 missed, 2 called ambiguous, 4 false alarm |

## By document

| PDF | Layout | Harder because of | Right result | Same value | Mistakes |
| --- | --- | --- | --- | --- | --- |
| VA-0001 | memo | missing fields, repeated values, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/14) | 14 missed, 2 false alarm |
| VA-0002 | leaders | illegible value | 50.0% (8/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous, 1 unclear not noticed |
| VA-0003 | memo | missing fields, competing numbers | 62.5% (10/16) | 53.8% (7/13) | 4 missed, 2 called ambiguous |
| VA-0004 | leaders | – | 56.2% (9/16) | 56.2% (9/16) | 4 missed, 3 called ambiguous |
| VA-0005 | memo | missing fields | 68.8% (11/16) | 60.0% (6/10) | 3 missed, 1 called ambiguous, 1 false alarm |
| VA-0006 | leaders | missing fields, misspelled label, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0007 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 4 missed, 3 called ambiguous |
| VA-0008 | leaders | missing fields, competing numbers | 81.2% (13/16) | 83.3% (10/12) | 2 called ambiguous, 1 false alarm |
| VA-0009 | memo | missing fields, repeated values | 56.2% (9/16) | 53.3% (8/15) | 4 missed, 3 called ambiguous |
| VA-0010 | leaders | missing fields, repeated values, scanned page | 0.0% (0/16) | 0.0% (0/13) | 13 missed, 3 false alarm |
| VA-0011 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 4 missed, 3 called ambiguous |
| VA-0012 | leaders | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 4 missed, 3 called ambiguous |
| VA-0013 | memo | missing fields, repeated values, competing numbers | 50.0% (8/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous |
| VA-0014 | leaders | missing fields, conflicting values, misspelled label | 62.5% (10/16) | 58.3% (7/12) | 3 missed, 2 called ambiguous, 1 chose anyway |
| VA-0015 | memo | missing fields, competing numbers | 50.0% (8/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous, 1 false value |
| VA-0016 | leaders | missing fields, repeated values, ambiguous label | 50.0% (8/16) | 57.1% (8/14) | 1 missed, 5 called ambiguous, 2 unclear not noticed |
| VA-0017 | memo | missing fields, approximate value, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous |
| VA-0018 | leaders | missing fields, repeated values, range, scanned page | 0.0% (0/16) | 0.0% (0/11) | 11 missed, 5 false alarm |
| VA-0019 | memo | missing fields, repeated values, range, competing numbers | 56.2% (9/16) | 57.1% (8/14) | 4 missed, 2 called ambiguous, 1 false value |
| VA-0020 | leaders | missing fields, competing numbers | 81.2% (13/16) | 76.9% (10/13) | 1 missed, 2 called ambiguous |
| VA-0021 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous |
| VA-0022 | leaders | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 4 missed, 3 called ambiguous |
| VA-0023 | memo | missing fields, repeated values, misspelled label, competing numbers | 75.0% (12/16) | 75.0% (9/12) | 2 missed, 1 called ambiguous, 1 false alarm |
| VA-0024 | leaders | missing fields, approximate value, competing numbers | 56.2% (9/16) | 45.5% (5/11) | 1 missed, 5 called ambiguous, 1 false alarm |
| VA-0025 | memo | missing fields, misspelled label, competing numbers | 68.8% (11/16) | 64.3% (9/14) | 2 missed, 3 called ambiguous |
| VA-0026 | leaders | missing fields, repeated values, competing numbers | 50.0% (8/16) | 50.0% (6/12) | 2 missed, 4 called ambiguous, 2 false alarm |
| VA-0027 | memo | missing fields, repeated values, illegible value, competing numbers | 62.5% (10/16) | 66.7% (8/12) | 3 missed, 1 called ambiguous, 1 false alarm, 1 unclear not noticed |
| VA-0028 | leaders | missing fields, repeated values, approximate value, competing numbers | 81.2% (13/16) | 78.6% (11/14) | 1 missed, 2 called ambiguous |
| VA-0029 | memo | missing fields | 50.0% (8/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous, 1 false alarm |
| VA-0030 | leaders | missing fields, misspelled label | 68.8% (11/16) | 66.7% (10/15) | 3 missed, 2 called ambiguous |
| VA-0031 | memo | – | 56.2% (9/16) | 56.2% (9/16) | 5 missed, 2 called ambiguous |
| VA-0032 | leaders | – | 56.2% (9/16) | 56.2% (9/16) | 4 missed, 3 called ambiguous |
| VA-0033 | memo | missing fields, repeated values, approximate value, misspelled label, competing numbers | 50.0% (8/16) | 42.9% (6/14) | 4 missed, 4 called ambiguous |
| VA-0034 | leaders | missing fields, conflicting values, illegible value | 62.5% (10/16) | 60.0% (6/10) | 3 missed, 1 called ambiguous, 1 false value, 1 unclear not noticed |
| VA-0035 | memo | missing fields, competing numbers | 56.2% (9/16) | 46.2% (6/13) | 4 missed, 3 called ambiguous |
| VA-0036 | leaders | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 2 missed, 5 called ambiguous |
| VA-0037 | memo | missing fields, repeated values, competing numbers | 50.0% (8/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous, 1 false alarm |
| VA-0038 | leaders | missing fields, competing numbers | 56.2% (9/16) | 41.7% (5/12) | 2 missed, 5 called ambiguous |
| VA-0039 | memo | missing fields, range, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 4 missed, 3 called ambiguous |
| VA-0040 | leaders | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 4 missed, 3 called ambiguous |
| VA-0041 | memo | missing fields, competing numbers | 68.8% (11/16) | 64.3% (9/14) | 3 missed, 2 called ambiguous |
| VA-0042 | leaders | missing fields | 62.5% (10/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous |
| VA-0043 | memo | missing fields, repeated values, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 4 missed, 2 called ambiguous |
| VA-0044 | leaders | missing fields, competing numbers | 75.0% (12/16) | 69.2% (9/13) | 1 missed, 3 called ambiguous |
| VA-0045 | memo | missing fields, repeated values, conflicting values, scanned page | 0.0% (0/16) | 0.0% (0/12) | 12 missed, 3 false alarm, 1 unclear not noticed |
| VA-0046 | leaders | missing fields, misspelled label, competing numbers | 56.2% (9/16) | 57.1% (8/14) | 4 missed, 2 called ambiguous, 1 false alarm |
| VA-0047 | memo | missing fields, conflicting values, ambiguous label, competing numbers | 50.0% (8/16) | 36.4% (4/11) | 5 missed, 2 called ambiguous, 1 false alarm |
| VA-0048 | leaders | missing fields, repeated values | 81.2% (13/16) | 75.0% (9/12) | 2 missed, 1 called ambiguous |
| VA-0049 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 53.8% (7/13) | 4 missed, 2 called ambiguous, 1 false alarm |
| VA-0050 | leaders | range, competing numbers | 62.5% (10/16) | 62.5% (10/16) | 3 missed, 3 called ambiguous |
| VA-0051 | memo | range | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0052 | leaders | missing fields, approximate value, range, illegible value, competing numbers | 50.0% (8/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous, 1 unclear not noticed |
| VA-0053 | memo | missing fields, approximate value, conflicting values, competing numbers | 68.8% (11/16) | 61.5% (8/13) | 3 missed, 2 called ambiguous |
| VA-0054 | leaders | missing fields, competing numbers | 56.2% (9/16) | 53.8% (7/13) | 4 missed, 2 called ambiguous, 1 false value |
| VA-0055 | memo | missing fields, conflicting values, competing numbers | 56.2% (9/16) | 54.5% (6/11) | 4 missed, 1 called ambiguous, 1 false alarm, 1 unclear not noticed |
| VA-0056 | leaders | missing fields | 62.5% (10/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous |
| VA-0057 | memo | missing fields, illegible value, misspelled label, competing numbers | 56.2% (9/16) | 57.1% (8/14) | 5 missed, 1 called ambiguous, 1 unclear not noticed |
| VA-0058 | leaders | missing fields, approximate value | 56.2% (9/16) | 46.2% (6/13) | 3 missed, 4 called ambiguous |
| VA-0059 | memo | missing fields, ambiguous label, competing numbers | 50.0% (8/16) | 46.2% (6/13) | 5 missed, 2 called ambiguous, 1 false value |
| VA-0060 | leaders | missing fields, repeated values, competing numbers | 68.8% (11/16) | 66.7% (10/15) | 1 missed, 4 called ambiguous |
| VA-0061 | memo | missing fields, repeated values, approximate value, ambiguous label, competing numbers | 50.0% (8/16) | 42.9% (6/14) | 5 missed, 3 called ambiguous |
| VA-0062 | leaders | missing fields, conflicting values | 68.8% (11/16) | 61.5% (8/13) | 1 missed, 4 called ambiguous |
| VA-0063 | memo | missing fields, approximate value, misspelled label | 56.2% (9/16) | 53.8% (7/13) | 5 missed, 1 called ambiguous, 1 false value |
| VA-0064 | leaders | missing fields | 50.0% (8/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0065 | memo | missing fields, repeated values, range | 75.0% (12/16) | 66.7% (8/12) | 2 missed, 2 called ambiguous |
| VA-0066 | leaders | – | 56.2% (9/16) | 56.2% (9/16) | 4 missed, 3 called ambiguous |
| VA-0067 | memo | missing fields, repeated values, competing numbers | 62.5% (10/16) | 58.3% (7/12) | 3 missed, 2 called ambiguous, 1 false alarm |
| VA-0068 | leaders | missing fields, illegible value, competing numbers | 68.8% (11/16) | 63.6% (7/11) | 2 missed, 2 called ambiguous, 1 unclear not noticed |
| VA-0069 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous |
| VA-0070 | leaders | missing fields, competing numbers | 68.8% (11/16) | 54.5% (6/11) | 2 missed, 3 called ambiguous |
| VA-0071 | memo | missing fields, competing numbers | 62.5% (10/16) | 58.3% (7/12) | 3 missed, 2 called ambiguous, 1 false alarm |
| VA-0072 | leaders | – | 43.8% (7/16) | 43.8% (7/16) | 2 missed, 7 called ambiguous |
| VA-0073 | memo | missing fields, repeated values | 50.0% (8/16) | 50.0% (7/14) | 5 missed, 2 called ambiguous, 1 false alarm |
| VA-0074 | leaders | missing fields, repeated values, approximate value, competing numbers | 56.2% (9/16) | 53.8% (7/13) | 2 missed, 4 called ambiguous, 1 false alarm |
| VA-0075 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous |
| VA-0076 | leaders | missing fields, competing numbers | 50.0% (8/16) | 46.7% (7/15) | 2 missed, 6 called ambiguous |
| VA-0077 | memo | missing fields, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 4 missed, 2 called ambiguous |
| VA-0078 | leaders | missing fields, competing numbers | 62.5% (10/16) | 64.3% (9/14) | 1 missed, 4 called ambiguous, 1 false alarm |
| VA-0079 | memo | missing fields, repeated values, approximate value, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 4 missed, 2 called ambiguous |
| VA-0080 | leaders | missing fields, repeated values, ambiguous label, competing numbers | 62.5% (10/16) | 61.5% (8/13) | 2 missed, 3 called ambiguous, 1 unclear not noticed |
| VA-0081 | memo | missing fields, competing numbers | 50.0% (8/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous |
| VA-0082 | leaders | repeated values, conflicting values, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 2 missed, 5 called ambiguous |
| VA-0083 | memo | missing fields, range, conflicting values | 75.0% (12/16) | 69.2% (9/13) | 4 missed |
| VA-0084 | leaders | missing fields, repeated values | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0085 | memo | missing fields, competing numbers | 50.0% (8/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous, 1 false value |
| VA-0086 | leaders | missing fields | 50.0% (8/16) | 46.7% (7/15) | 2 missed, 6 called ambiguous |
| VA-0087 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 4 missed, 3 called ambiguous |
| VA-0088 | leaders | missing fields, repeated values, conflicting values, competing numbers | 62.5% (10/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous |
| VA-0089 | memo | missing fields | 50.0% (8/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous |
| VA-0090 | leaders | missing fields, repeated values, competing numbers | 62.5% (10/16) | 57.1% (8/14) | 1 missed, 5 called ambiguous |
| VA-0091 | memo | missing fields, repeated values, misspelled label | 50.0% (8/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous, 1 false alarm |
| VA-0092 | leaders | missing fields | 50.0% (8/16) | 41.7% (5/12) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0093 | memo | repeated values, competing numbers | 56.2% (9/16) | 56.2% (9/16) | 5 missed, 2 called ambiguous |
| VA-0094 | leaders | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 4 missed, 3 called ambiguous |
| VA-0095 | memo | missing fields, range | 62.5% (10/16) | 57.1% (8/14) | 4 missed, 2 called ambiguous |
| VA-0096 | leaders | missing fields, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0097 | memo | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 4 missed, 3 called ambiguous |
| VA-0098 | leaders | missing fields, range, competing numbers | 68.8% (11/16) | 58.3% (7/12) | 1 missed, 4 called ambiguous |
| VA-0099 | memo | missing fields, competing numbers | 56.2% (9/16) | 50.0% (6/12) | 3 missed, 3 called ambiguous, 1 false alarm |
| VA-0100 | leaders | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 1 missed, 6 called ambiguous |
| VA-0101 | memo | missing fields, competing numbers | 56.2% (9/16) | 50.0% (7/14) | 5 missed, 2 called ambiguous |
| VA-0102 | leaders | missing fields, approximate value, competing numbers | 62.5% (10/16) | 60.0% (9/15) | 2 missed, 4 called ambiguous |
| VA-0103 | memo | missing fields, misspelled label, competing numbers | 50.0% (8/16) | 53.8% (7/13) | 3 missed, 3 called ambiguous, 1 false value, 1 false alarm |
| VA-0104 | leaders | missing fields, approximate value, competing numbers | 75.0% (12/16) | 69.2% (9/13) | 1 missed, 3 called ambiguous |
| VA-0105 | memo | missing fields | 43.8% (7/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous, 1 false alarm |
| VA-0106 | leaders | missing fields | 50.0% (8/16) | 42.9% (6/14) | 3 missed, 5 called ambiguous |
| VA-0107 | memo | missing fields, competing numbers | 43.8% (7/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous, 1 false alarm |
| VA-0108 | leaders | competing numbers | 62.5% (10/16) | 62.5% (10/16) | 2 missed, 4 called ambiguous |
| VA-0109 | memo | competing numbers | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0110 | leaders | missing fields | 68.8% (11/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous |
| VA-0111 | memo | missing fields, range, ambiguous label, competing numbers | 56.2% (9/16) | 53.8% (7/13) | 4 missed, 2 called ambiguous, 1 unclear not noticed |
| VA-0112 | leaders | missing fields, competing numbers | 68.8% (11/16) | 64.3% (9/14) | 3 missed, 2 called ambiguous |
| VA-0113 | memo | – | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0114 | leaders | missing fields, competing numbers | 43.8% (7/16) | 35.7% (5/14) | 3 missed, 6 called ambiguous |
| VA-0115 | memo | missing fields, repeated values, range, misspelled label, competing numbers | 43.8% (7/16) | 42.9% (6/14) | 5 missed, 3 called ambiguous, 1 false alarm |
| VA-0116 | leaders | missing fields | 50.0% (8/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0117 | memo | competing numbers | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0118 | leaders | missing fields, competing numbers | 62.5% (10/16) | 61.5% (8/13) | 3 missed, 2 called ambiguous, 1 false alarm |
| VA-0119 | memo | missing fields | 50.0% (8/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous |
| VA-0120 | leaders | missing fields, repeated values, competing numbers | 62.5% (10/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous, 1 false alarm |
| VA-0121 | memo | missing fields, competing numbers | 62.5% (10/16) | 53.8% (7/13) | 4 missed, 2 called ambiguous |
| VA-0122 | leaders | conflicting values, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 2 missed, 5 called ambiguous |
| VA-0123 | memo | competing numbers | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0124 | leaders | missing fields, repeated values, range, ambiguous label, competing numbers | 62.5% (10/16) | 61.5% (8/13) | 1 missed, 4 called ambiguous, 1 chose anyway |
| VA-0125 | memo | missing fields, conflicting values, ambiguous label, illegible value | 62.5% (10/16) | 54.5% (6/11) | 5 missed, 1 unclear not noticed |
| VA-0126 | leaders | missing fields, illegible value, competing numbers | 56.2% (9/16) | 50.0% (6/12) | 2 missed, 4 called ambiguous, 1 unclear not noticed |
| VA-0127 | memo | missing fields, competing numbers | 56.2% (9/16) | 50.0% (7/14) | 5 missed, 2 called ambiguous |
| VA-0128 | leaders | missing fields, repeated values, competing numbers | 50.0% (8/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous, 1 false value |
| VA-0129 | memo | missing fields | 37.5% (6/16) | 42.9% (6/14) | 5 missed, 3 called ambiguous, 2 false alarm |
| VA-0130 | leaders | missing fields, range, competing numbers | 50.0% (8/16) | 46.7% (7/15) | 3 missed, 5 called ambiguous |
| VA-0131 | memo | missing fields, competing numbers | 50.0% (8/16) | 53.3% (8/15) | 5 missed, 2 called ambiguous, 1 false value |
| VA-0132 | leaders | missing fields, repeated values, approximate value | 56.2% (9/16) | 53.3% (8/15) | 4 missed, 3 called ambiguous |
| VA-0133 | memo | missing fields, repeated values, competing numbers | 43.8% (7/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous, 1 false alarm |
| VA-0134 | leaders | competing numbers | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0135 | memo | missing fields, approximate value, scanned page | 0.0% (0/16) | 0.0% (0/14) | 14 missed, 2 false alarm |
| VA-0136 | leaders | missing fields, competing numbers | 68.8% (11/16) | 63.6% (7/11) | 1 missed, 3 called ambiguous, 1 false alarm |
| VA-0137 | memo | missing fields, competing numbers | 50.0% (8/16) | 50.0% (7/14) | 5 missed, 2 called ambiguous, 1 false alarm |
| VA-0138 | leaders | missing fields, competing numbers | 62.5% (10/16) | 50.0% (6/12) | 2 missed, 4 called ambiguous |
| VA-0139 | memo | missing fields, approximate value, misspelled label, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/12) | 12 missed, 4 false alarm |
| VA-0140 | leaders | missing fields, ambiguous label, competing numbers | 50.0% (8/16) | 50.0% (6/12) | 4 missed, 2 called ambiguous, 2 unclear not noticed |
| VA-0141 | memo | missing fields, repeated values, competing numbers | 68.8% (11/16) | 64.3% (9/14) | 4 missed, 1 called ambiguous |
| VA-0142 | leaders | missing fields | 62.5% (10/16) | 60.0% (9/15) | 3 missed, 3 called ambiguous |
| VA-0143 | memo | missing fields | 62.5% (10/16) | 53.8% (7/13) | 4 missed, 2 called ambiguous |
| VA-0144 | leaders | repeated values | 56.2% (9/16) | 56.2% (9/16) | 3 missed, 4 called ambiguous |
| VA-0145 | memo | range | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0146 | leaders | missing fields, conflicting values, competing numbers | 68.8% (11/16) | 58.3% (7/12) | 3 missed, 2 called ambiguous |
| VA-0147 | memo | missing fields | 56.2% (9/16) | 57.1% (8/14) | 4 missed, 2 called ambiguous, 1 false alarm |
| VA-0148 | leaders | missing fields, range, scanned page | 0.0% (0/16) | 0.0% (0/15) | 15 missed, 1 false alarm |
| VA-0149 | memo | repeated values, range, competing numbers | 56.2% (9/16) | 56.2% (9/16) | 5 missed, 2 called ambiguous |
| VA-0150 | leaders | missing fields, competing numbers | 68.8% (11/16) | 66.7% (10/15) | 2 missed, 3 called ambiguous |
| VA-0151 | memo | missing fields, misspelled label, competing numbers | 68.8% (11/16) | 61.5% (8/13) | 3 missed, 2 called ambiguous |
| VA-0152 | leaders | missing fields, approximate value, competing numbers | 37.5% (6/16) | 35.7% (5/14) | 3 missed, 6 called ambiguous, 1 false alarm |
| VA-0153 | memo | missing fields, approximate value, competing numbers | 50.0% (8/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous |
| VA-0154 | leaders | missing fields, repeated values, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 2 missed, 5 called ambiguous |
| VA-0155 | memo | missing fields, illegible value, competing numbers | 56.2% (9/16) | 53.8% (7/13) | 4 missed, 2 called ambiguous, 1 chose anyway |
| VA-0156 | leaders | missing fields, ambiguous label, illegible value, scanned page | 6.2% (1/16) | 0.0% (0/10) | 10 missed, 2 false alarm, 3 unclear not noticed |
| VA-0157 | memo | missing fields, approximate value | 56.2% (9/16) | 53.8% (7/13) | 4 missed, 2 called ambiguous, 1 false alarm |
| VA-0158 | leaders | missing fields, repeated values, approximate value, competing numbers | 50.0% (8/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0159 | memo | missing fields, repeated values, competing numbers | 50.0% (8/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous |
| VA-0160 | leaders | missing fields, repeated values, conflicting values, illegible value | 56.2% (9/16) | 58.3% (7/12) | 3 missed, 2 called ambiguous, 1 chose anyway, 1 unclear not noticed |
| VA-0161 | memo | missing fields, competing numbers | 62.5% (10/16) | 57.1% (8/14) | 4 missed, 2 called ambiguous |
| VA-0162 | leaders | missing fields, competing numbers | 56.2% (9/16) | 50.0% (7/14) | 4 missed, 3 called ambiguous |
| VA-0163 | memo | missing fields, repeated values, approximate value | 62.5% (10/16) | 57.1% (8/14) | 4 missed, 2 called ambiguous |
| VA-0164 | leaders | missing fields, repeated values | 50.0% (8/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0165 | memo | missing fields, repeated values | 62.5% (10/16) | 50.0% (6/12) | 3 missed, 3 called ambiguous |
| VA-0166 | leaders | missing fields | 50.0% (8/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous |
| VA-0167 | memo | repeated values, misspelled label, competing numbers | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0168 | leaders | missing fields, competing numbers | 43.8% (7/16) | 46.7% (7/15) | 3 missed, 5 called ambiguous, 1 false alarm |
| VA-0169 | memo | – | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0170 | leaders | missing fields, repeated values | 56.2% (9/16) | 57.1% (8/14) | 2 missed, 4 called ambiguous, 1 false alarm |
| VA-0171 | memo | missing fields | 50.0% (8/16) | 50.0% (7/14) | 5 missed, 2 called ambiguous, 1 false alarm |
| VA-0172 | leaders | missing fields, misspelled label, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 2 missed, 5 called ambiguous |
| VA-0173 | memo | missing fields, illegible value, competing numbers | 62.5% (10/16) | 58.3% (7/12) | 4 missed, 1 called ambiguous, 1 unclear not noticed |
| VA-0174 | leaders | missing fields, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0175 | memo | approximate value, competing numbers | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0176 | leaders | missing fields, approximate value | 50.0% (8/16) | 50.0% (6/12) | 2 missed, 4 called ambiguous, 1 false value, 1 false alarm |
| VA-0177 | memo | missing fields, competing numbers | 50.0% (8/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous |
| VA-0178 | leaders | – | 50.0% (8/16) | 50.0% (8/16) | 3 missed, 5 called ambiguous |
| VA-0179 | memo | missing fields, competing numbers | 68.8% (11/16) | 64.3% (9/14) | 3 missed, 2 called ambiguous |
| VA-0180 | leaders | missing fields, competing numbers | 50.0% (8/16) | 46.7% (7/15) | 3 missed, 5 called ambiguous |
| VA-0181 | memo | missing fields | 56.2% (9/16) | 53.8% (7/13) | 4 missed, 2 called ambiguous, 1 false value |
| VA-0182 | leaders | missing fields, competing numbers | 56.2% (9/16) | 60.0% (9/15) | 4 missed, 2 called ambiguous, 1 false alarm |
| VA-0183 | memo | missing fields | 62.5% (10/16) | 60.0% (9/15) | 4 missed, 2 called ambiguous |
| VA-0184 | leaders | missing fields, repeated values, competing numbers | 43.8% (7/16) | 53.8% (7/13) | 3 missed, 3 called ambiguous, 1 false value, 2 false alarm |
| VA-0185 | memo | missing fields, repeated values, competing numbers | 56.2% (9/16) | 57.1% (8/14) | 4 missed, 2 called ambiguous, 1 false alarm |
| VA-0186 | leaders | missing fields | 43.8% (7/16) | 46.7% (7/15) | 5 missed, 3 called ambiguous, 1 false alarm |
| VA-0187 | memo | missing fields, ambiguous label, competing numbers | 56.2% (9/16) | 58.3% (7/12) | 4 missed, 1 called ambiguous, 1 false alarm, 1 unclear not noticed |
| VA-0188 | leaders | missing fields | 56.2% (9/16) | 53.3% (8/15) | 3 missed, 4 called ambiguous |
| VA-0189 | memo | approximate value, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/16) | 16 missed |
| VA-0190 | leaders | missing fields, misspelled label, competing numbers | 56.2% (9/16) | 53.3% (8/15) | 2 missed, 5 called ambiguous |
| VA-0191 | memo | missing fields, repeated values | 56.2% (9/16) | 50.0% (6/12) | 4 missed, 2 called ambiguous, 1 false value |
| VA-0192 | leaders | missing fields, approximate value, competing numbers | 50.0% (8/16) | 50.0% (7/14) | 3 missed, 4 called ambiguous, 1 false alarm |
| VA-0193 | memo | missing fields, misspelled label, competing numbers | 50.0% (8/16) | 50.0% (7/14) | 5 missed, 2 called ambiguous, 1 false alarm |
| VA-0194 | leaders | missing fields, repeated values, range | 56.2% (9/16) | 60.0% (9/15) | 4 missed, 2 called ambiguous, 1 false alarm |
| VA-0195 | memo | misspelled label, competing numbers | 50.0% (8/16) | 50.0% (8/16) | 4 missed, 4 called ambiguous |
| VA-0196 | leaders | missing fields, misspelled label, competing numbers | 56.2% (9/16) | 46.2% (6/13) | 2 missed, 5 called ambiguous |
| VA-0197 | memo | – | 50.0% (8/16) | 50.0% (8/16) | 5 missed, 3 called ambiguous |
| VA-0198 | leaders | missing fields, range, misspelled label, competing numbers | 50.0% (8/16) | 53.3% (8/15) | 7 called ambiguous, 1 false value |
| VA-0199 | memo | missing fields, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/13) | 13 missed, 3 false alarm |
| VA-0200 | leaders | missing fields | 43.8% (7/16) | 42.9% (6/14) | 3 missed, 5 called ambiguous, 1 false value |

## Every mistake, worst first

Fields of a failed PDF are left out here.

| PDF | Field | Result | Right answer | Reader | Evidence |
| --- | --- | --- | --- | --- | --- |
| VA-0015 | `main_homes` | false value | not in the document | found: 2 from “2” | p. 1: Counting this one, accessory dwellings will number 2. |
| VA-0019 | `main_homes` | false value | not in the document | found: 2 from “2” | p. 1: Counting this one, accessory dwellings will number 2. |
| VA-0034 | `covered_sqft` | false value | not in the document | found: 1616.0 from “1616 ft²” | p. 1: Floor space, every building … 1616 ft² |
| VA-0054 | `covered_sqft` | false value | not in the document | found: 4706.0 from “4706 SF” | p. 1: Floor space, every building … 4706 SF |
| VA-0059 | `main_homes` | false value | not in the document | found: 3 from “3” | p. 1: Counting this one, accessory dwellings will number 3. |
| VA-0063 | `main_homes` | false value | not in the document | found: 3 from “3” | p. 1: Counting this one, accessory dwellings will number 3. |
| VA-0085 | `main_homes` | false value | not in the document | found: 2 from “2” | p. 1: Counting this one, accessory dwellings will number 2. |
| VA-0103 | `covered_sqft` | false value | not in the document | found: 1596.0 from “1,596 SF” | p. 1: Taking every building and every floor, we reach 1,596 SF. |
| VA-0128 | `main_homes` | false value | not in the document | found: 1 from “1” | p. 1: Counting this one, accessory dwellings will number 1. |
| VA-0131 | `main_homes` | false value | not in the document | found: 2 from “2” | p. 1: Counting this one, accessory dwellings will number 2. |
| VA-0176 | `covered_sqft` | false value | not in the document | found: 1748.0 from “1,748 sq. ft.” | p. 1: All floors, all buildings … 1,748 sq. ft. |
| VA-0181 | `covered_sqft` | false value | not in the document | found: 5973.0 from “5973 SF” | p. 1: The land we own covers 5973 SF. |
| VA-0184 | `covered_sqft` | false value | not in the document | found: 2622.0 from “2,622 sq. ft.” | p. 2: All floors, all buildings … 2,622 sq. ft. |
| VA-0191 | `main_homes` | false value | not in the document | found: 3 from “3” | p. 1: Counting this one, accessory dwellings will number 3. |
| VA-0198 | `total_floor_sqft` | false value | not in the document | found: 837.0 from “837 sf” | p. 2: Bacykard home, floor space … 837 sf |
| VA-0200 | `covered_sqft` | false value | not in the document | found: 2678.0 from “2,678 SF” | p. 1: All floors, all buildings … 2,678 SF |
| VA-0014 | `lot_sqft` | chose anyway | conflicting: “2,752 ft²” and “2760 sf” | found: 2752.0 from “2,752 ft²” | p. 1: Area of parcel … 2,752 ft² |
| VA-0124 | `covered_sqft` | chose anyway | ambiguous: “1,448 sq. ft.” | found: 1675.0 from “1,675 ft²” | p. 1: All floors, all buildings … 1,675 ft² |
| VA-0155 | `main_homes` | chose anyway | there, but unreadable | found: 1 from “1” | p. 1: Counting this one, accessory dwellings will number 1. |
| VA-0160 | `lot_sqft` | chose anyway | conflicting: “5,904 sq. ft.” and “5,900 SF” | found: 5904.0 from “5,904 sq. ft.” | p. 1: Area of parcel … 5,904 sq. ft. |
| VA-0002 | `covered_sqft` | called ambiguous | 1711.0 from “1,711 ft²” | ambiguous: conflicting: “1,711 ft²” and “2,228 sq. ft.” | p. 1: Roofed area on the lot … 1,711 ft² / p. 1: All floors, all buildings … 2,228 sq. ft. |
| VA-0002 | `side_setback_narrowest_ft` | called ambiguous | 3.0 from “3'-0"” | ambiguous: ambiguous: “3'-0"” | p. 1: Side boundary at nearest … 3'-0" |
| VA-0003 | `covered_sqft` | called ambiguous | 1648.0 from “1,648 sf” | ambiguous: conflicting: “1,648 sf” and “8940 sf” | p. 1: Seen from above, buildings take up 1,648 sf of the ground. / p. 1: The land we own covers 8940 sf. |
| VA-0003 | `side_setback_narrowest_ft` | called ambiguous | 7.5 from “7.5 feet” | ambiguous: ambiguous: “7.5 feet” | p. 1: The closest corner comes within 7.5 feet of the side boundary. |
| VA-0004 | `lot_sqft` | called ambiguous | 7560.0 from “7560 ft²” | ambiguous: ambiguous: “7560 ft²” | p. 1: Land area … 7560 ft² |
| VA-0004 | `covered_sqft` | called ambiguous | 1561.0 from “1561 SF” | ambiguous: conflicting: “1561 SF” and “1,430 square feet” | p. 1: Roofed area on the lot … 1561 SF / p. 1: Floor space, every building … 1,430 square feet |
| VA-0004 | `side_setback_narrowest_ft` | called ambiguous | 6.5 from “6'-6"” | ambiguous: ambiguous: “6'-6"” | p. 1: Side boundary, closest point … 6'-6" |
| VA-0005 | `covered_sqft` | called ambiguous | 2040.0 from “2,040 SF” | ambiguous: conflicting: “2,040 SF” and “0.098 acre” | p. 1: Seen from above, buildings take up 2,040 SF of the ground. / p. 1: The land we own covers 0.098 acre. |
| VA-0006 | `lot_sqft` | called ambiguous | 8850.0 from “8,850 sq. ft.” | ambiguous: ambiguous: “8,850 sq. ft.” | p. 1: Land area … 8,850 sq. ft. |
| VA-0006 | `covered_sqft` | called ambiguous | 1657.0 from “1,657 square feet” | ambiguous: conflicting: “1,657 square feet” and “2,532 sq. ft.” | p. 1: Ground covered by buildings … 1,657 square feet / p. 1: Floor space, every building … 2,532 sq. ft. |
| VA-0006 | `side_setback_narrowest_ft` | called ambiguous | 6.0 from “6 ft” | ambiguous: ambiguous: “6 ft” | p. 1: Side boundary, closest point … 6 ft |
| VA-0007 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “2” and “1” | p. 1: Counting this one, accessory dwellings will number 2. / p. 1: Main residences on our land: 1. |
| VA-0007 | `covered_sqft` | called ambiguous | 1187.0 from “1,187 square feet” | ambiguous: conflicting: “2,998 sf” and “1,187 square feet” and “1160 SF” | p. 1: The land we own covers 2,998 sf. / p. 1: Seen from above, buildings take up 1,187 square feet of the ground. / p. 1: Taking every building and every floor, we reach 1160 SF. |
| VA-0007 | `side_setback_narrowest_ft` | called ambiguous | 7.0 from “7.0 ft” | ambiguous: ambiguous: “7.0 ft” | p. 1: The closest corner comes within 7.0 ft of the side boundary. |
| VA-0008 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: ambiguous: “2” | p. 1: Backyard home: bedrooms … 2 |
| VA-0008 | `side_setback_narrowest_ft` | called ambiguous | 2.5 from “2.5 ft” | ambiguous: ambiguous: “2.5 ft” | p. 1: Side boundary, closest point … 2.5 ft |
| VA-0009 | `main_homes` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “3” | p. 1: Main residences on our land: 2. / p. 1: Counting this one, accessory dwellings will number 3. / p. 2: Counting this one, accessory dwellings will number 3. |
| VA-0009 | `covered_sqft` | called ambiguous | 2203.0 from “2203 sq. ft.” | ambiguous: conflicting: “6,750 SF” and “2203 sq. ft.” | p. 1: The land we own covers 6,750 SF. / p. 1: Seen from above, buildings take up 2203 sq. ft. of the ground. |
| VA-0009 | `side_setback_narrowest_ft` | called ambiguous | 7.5 from “7 ft 6 in” | ambiguous: ambiguous: “7 ft 6 in” | p. 1: The closest corner comes within 7 ft 6 in of the side boundary. |
| VA-0011 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “1” and “3” | p. 2: Main residences on our land: 1. / p. 2: Counting this one, accessory dwellings will number 3. |
| VA-0011 | `covered_sqft` | called ambiguous | 2363.0 from “2,363 sq. ft.” | ambiguous: conflicting: “2,363 sq. ft.” and “2,672 sq. ft.” | p. 2: Seen from above, buildings take up 2,363 sq. ft. of the ground. / p. 2: Taking every building and every floor, we reach 2,672 sq. ft. |
| VA-0011 | `side_setback_narrowest_ft` | called ambiguous | 3.0 from “3.0 ft” | ambiguous: ambiguous: “3.0 ft” | p. 2: The closest corner comes within 3.0 ft of the side boundary. |
| VA-0012 | `covered_sqft` | called ambiguous | 1389.0 from “1389 ft²” | ambiguous: conflicting: “1389 ft²” and “1321 SF” | p. 2: Ground covered by buildings … 1389 ft² / p. 2: Floor space, every building … 1321 SF |
| VA-0012 | `side_setback_average_ft` | called ambiguous | 3.5 from “3.5 feet” | ambiguous: ambiguous: “3 ft” and “3.5 feet” | p. 2: Side boundary, closest point … 3 ft / p. 2: Side boundary, typical distance … 3.5 feet |
| VA-0012 | `side_setback_narrowest_ft` | called ambiguous | 3.0 from “3 ft” | ambiguous: ambiguous: “3 ft” | p. 2: Side boundary, closest point … 3 ft |
| VA-0013 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “1” and “2” | p. 2: Main residences on our land: 1. / p. 2: Counting this one, accessory dwellings will number 2. |
| VA-0013 | `covered_sqft` | called ambiguous | 1709.0 from “1,709 square feet” and “1709 square feet” | ambiguous: conflicting: “1,709 square feet” and “0.071 acre” and “3,308 sf” and “1709 square feet” | p. 2: Seen from above, buildings take up 1,709 square feet of the ground. / p. 2: The land we own covers 0.071 acre. / p. 2: Taking every building and every floor, we reach 3,308 sf. / p. 3: Seen from above, buildings take up 1709 square feet of the ground. |
| VA-0013 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2'” | ambiguous: ambiguous: “2'” | p. 2: The closest corner comes within 2' of the side boundary. |
| VA-0014 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: ambiguous: “2” | p. 1: Backyard home: bedrooms … 2 |
| VA-0014 | `covered_sqft` | called ambiguous | 1616.0 from “1,616 ft²” | ambiguous: conflicting: “1,616 ft²” and “2,144 SF” and “2760 sf” | p. 1: Roofed area on the lot … 1,616 ft² / p. 1: Floor space, every building … 2,144 SF / p. 2: The land we own covers 2760 sf. |
| VA-0015 | `covered_sqft` | called ambiguous | 2619.0 from “2,619 sf” | ambiguous: conflicting: “4175 ft²” and “2,619 sf” and “4,024 ft²” | p. 1: The land we own covers 4175 ft². / p. 1: Seen from above, buildings take up 2,619 sf of the ground. / p. 1: Taking every building and every floor, we reach 4,024 ft². |
| VA-0015 | `side_setback_narrowest_ft` | called ambiguous | 6.0 from “6.0 ft” | ambiguous: ambiguous: “6.0 ft” | p. 1: The closest corner comes within 6.0 ft of the side boundary. |
| VA-0016 | `lot_sqft` | called ambiguous | 8289.0 from “8,289 SF” | ambiguous: ambiguous: “8,289 SF” | p. 1: Land area … 8,289 SF |
| VA-0016 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: ambiguous: “2” | p. 1: Backyard home: bedrooms … 2 |
| VA-0016 | `covered_sqft` | called ambiguous | 2158.0 from “2,158 sf” | ambiguous: conflicting: “2,158 sf” and “2,816 ft²” | p. 1: Ground covered by buildings … 2,158 sf / p. 1: All floors, all buildings … 2,816 ft² |
| VA-0016 | `height_ft` | called ambiguous | 17.0 from “17'-0"” | ambiguous: ambiguous: “17'-0"” | p. 1: Height of backyard home … 17'-0" |
| VA-0016 | `building_gap_ft` | called ambiguous | 14.0 from “14'” | ambiguous: ambiguous: “6 feet” | p. 1: Distance to boundary … 6 feet |
| VA-0017 | `covered_sqft` | called ambiguous | 2663.0 from “2,663 square feet” | ambiguous: conflicting: “6,120 SF” and “2,663 square feet” and “about 4534 sq. ft.” | p. 1: The land we own covers 6,120 SF. / p. 1: Seen from above, buildings take up 2,663 square feet of the ground. / p. 1: Taking every building and every floor, we reach about 4534 sq. ft. |
| VA-0017 | `side_setback_narrowest_ft` | called ambiguous | 6.0 from “6'-0"” | ambiguous: ambiguous: “6'-0"” | p. 1: The closest corner comes within 6'-0" of the side boundary. |
| VA-0019 | `covered_sqft` | called ambiguous | 1426.0 from “1,426 sf” | ambiguous: conflicting: “3344 ft²” and “1,426 sf” | p. 1: The land we own covers 3344 ft². / p. 1: Seen from above, buildings take up 1,426 sf of the ground. |
| VA-0019 | `side_setback_narrowest_ft` | called ambiguous | 0.0 from “0 ft” | ambiguous: ambiguous: “0 ft” | p. 1: The closest corner comes within 0 ft of the side boundary. |
| VA-0020 | `covered_sqft` | called ambiguous | 1438.0 from “1438 square feet” | ambiguous: conflicting: “1438 square feet” and “1,372 sq. ft.” | p. 2: Roofed area on the lot … 1438 square feet / p. 2: Floor space, every building … 1,372 sq. ft. |
| VA-0020 | `side_setback_narrowest_ft` | called ambiguous | 6.0 from “6'-0"” | ambiguous: ambiguous: “6'-0"” | p. 2: Side boundary at nearest … 6'-0" |
| VA-0021 | `covered_sqft` | called ambiguous | 1462.0 from “1,462 sq. ft.” | ambiguous: conflicting: “4,691 SF” and “1,462 sq. ft.” and “1,276 square feet” | p. 1: The land we own covers 4,691 SF. / p. 1: Seen from above, buildings take up 1,462 sq. ft. of the ground. / p. 1: Taking every building and every floor, we reach 1,276 square feet. |
| VA-0021 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2 feet” | ambiguous: ambiguous: “2 feet” | p. 1: The closest corner comes within 2 feet of the side boundary. |
| VA-0022 | `lot_sqft` | called ambiguous | 3960.0 from “3,960 SF” | ambiguous: ambiguous: “3,960 SF” | p. 1: Land area … 3,960 SF |
| VA-0022 | `covered_sqft` | called ambiguous | 1681.0 from “1,681 sf” | ambiguous: conflicting: “1,681 sf” and “1,716 ft²” | p. 1: Ground covered by buildings … 1,681 sf / p. 1: All floors, all buildings … 1,716 ft² |
| VA-0022 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2'” | ambiguous: ambiguous: “2'” | p. 1: Side boundary at nearest … 2' |
| VA-0023 | `side_setback_narrowest_ft` | called ambiguous | 0.5 from “0.5 feet” | ambiguous: ambiguous: “0.5 feet” | p. 1: The closest corner comes within 0.5 feet of the side boundary. |
| VA-0024 | `lot_sqft` | called ambiguous | 5985.0 from “5,985 square feet” | ambiguous: ambiguous: “5,985 square feet” | p. 1: Land area … 5,985 square feet |
| VA-0024 | `bedrooms` | called ambiguous | 1 from “1” | ambiguous: ambiguous: “1” | p. 1: Backyard home: bedrooms … 1 |
| VA-0024 | `covered_sqft` | called ambiguous | 1591.0 from “1591 ft²” | ambiguous: conflicting: “1591 ft²” and “2,544 square feet” | p. 1: Ground covered by buildings … 1591 ft² / p. 1: Floor space, every building … 2,544 square feet |
| VA-0024 | `side_setback_average_ft` | called ambiguous | 8.5 from “8.5 ft” | ambiguous: ambiguous: “8'” and “8.5 ft” | p. 1: Side boundary, closest point … 8' / p. 1: Side boundary, typical distance … 8.5 ft |
| VA-0024 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “8'” | ambiguous: ambiguous: “8'” | p. 1: Side boundary, closest point … 8' |
| VA-0025 | `total_floor_sqft` | called ambiguous | 1096.0 from “1096 sf” | ambiguous: ambiguous: “1096 sf” | p. 1: Taking every buidling and every floor, we reach 1096 sf. |
| VA-0025 | `covered_sqft` | called ambiguous | 1411.0 from “1,411 sf” | ambiguous: conflicting: “1,411 sf” and “7155 sf” | p. 1: Seen from above, buildings take up 1,411 sf of the ground. / p. 1: The land we own covers 7155 sf. |
| VA-0025 | `side_setback_narrowest_ft` | called ambiguous | 8.5 from “8.5'” | ambiguous: ambiguous: “8.5'” | p. 1: The closest corner comes within 8.5' of the side boundary. |
| VA-0026 | `lot_sqft` | called ambiguous | 4165.0 from “4,165 sf” | ambiguous: ambiguous: “4,165 sf” | p. 1: Land area … 4,165 sf |
| VA-0026 | `covered_sqft` | called ambiguous | 1749.0 from “1749 ft²” | ambiguous: conflicting: “1749 ft²” and “1,894 SF” | p. 1: Roofed area on the lot … 1749 ft² / p. 1: Floor space, every building … 1,894 SF |
| VA-0026 | `height_ft` | called ambiguous | 36.0 from “36.0 ft” | ambiguous: ambiguous: “36.0 ft” | p. 1: Height of backyard home … 36.0 ft |
| VA-0026 | `side_setback_narrowest_ft` | called ambiguous | 1.0 from “1'-0"” | ambiguous: ambiguous: “1'-0"” | p. 1: Side boundary at nearest … 1'-0" |
| VA-0027 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “2” and “1” | p. 2: Counting this one, accessory dwellings will number 2. / p. 2: Main residences on our land: 1. |
| VA-0028 | `height_ft` | called ambiguous | 17.0 from “17'” | ambiguous: ambiguous: “17'” | p. 1: Height of backyard home … 17' |
| VA-0028 | `side_setback_narrowest_ft` | called ambiguous | 6.0 from “6 ft” | ambiguous: ambiguous: “6 ft” | p. 1: Side boundary at nearest … 6 ft |
| VA-0029 | `covered_sqft` | called ambiguous | 2447.0 from “2447 SF” | ambiguous: conflicting: “2447 SF” and “7860 square feet” and “3,977 sf” | p. 1: Seen from above, buildings take up 2447 SF of the ground. / p. 1: The land we own covers 7860 square feet. / p. 1: Taking every building and every floor, we reach 3,977 sf. |
| VA-0029 | `side_setback_narrowest_ft` | called ambiguous | 0.0 from “0.0 ft” | ambiguous: ambiguous: “0.0 ft” | p. 1: The closest corner comes within 0.0 ft of the side boundary. |
| VA-0030 | `covered_sqft` | called ambiguous | 2058.0 from “2,058 SF” | ambiguous: conflicting: “2,058 SF” and “2426 sf” | p. 2: Ground covered by buildings … 2,058 SF / p. 2: All floors, all buildings … 2426 sf |
| VA-0030 | `side_setback_narrowest_ft` | called ambiguous | 3.0 from “3 feet” | ambiguous: ambiguous: “3 feet” | p. 2: Side boundary, closest point … 3 feet |
| VA-0031 | `covered_sqft` | called ambiguous | 1931.0 from “1,931 sf” | ambiguous: conflicting: “1,931 sf” and “3,390 sf” and “2872 SF” | p. 2: Seen from above, buildings take up 1,931 sf of the ground. / p. 2: The land we own covers 3,390 sf. / p. 2: Taking every building and every floor, we reach 2872 SF. |
| VA-0031 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “8.0 ft” | ambiguous: ambiguous: “8.0 ft” | p. 2: The closest corner comes within 8.0 ft of the side boundary. |
| VA-0032 | `lot_sqft` | called ambiguous | 9300.0 from “9,300 sf” | ambiguous: ambiguous: “9,300 sf” | p. 2: Land area … 9,300 sf |
| VA-0032 | `covered_sqft` | called ambiguous | 2507.0 from “2,507 ft²” | ambiguous: conflicting: “2,507 ft²” and “4,188 sq. ft.” | p. 2: Roofed area on the lot … 2,507 ft² / p. 2: All floors, all buildings … 4,188 sq. ft. |
| VA-0032 | `side_setback_narrowest_ft` | called ambiguous | 1.0 from “1'” | ambiguous: ambiguous: “1'” | p. 2: Side boundary, closest point … 1' |
| VA-0033 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “1” and “2” | p. 1: Main residences on our land: 1. / p. 1: Counting this one, accessory dwellings will number 2. |
| VA-0033 | `total_floor_sqft` | called ambiguous | 2668.0 from “2668 sf” | ambiguous: ambiguous: “2668 sf” | p. 1: Taking every buliding and every floor, we reach 2668 sf. |
| VA-0033 | `covered_sqft` | called ambiguous | 2724.0 from “2,724 sf” | ambiguous: conflicting: “5080 sq. ft.” and “2,724 sf” | p. 1: The land we own covers 5080 sq. ft. / p. 1: Seen from above, buildings take up 2,724 sf of the ground. |
| VA-0033 | `side_setback_narrowest_ft` | called ambiguous | 7.5 from “7.5 ft” | ambiguous: ambiguous: “7.5 ft” | p. 1: The closest corner comes within 7.5 ft of the side boundary. |
| VA-0034 | `bedrooms` | called ambiguous | 4 from “4” | ambiguous: ambiguous: “4” | p. 1: Backyard home: bedrooms … 4 |
| VA-0035 | `main_homes` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “1” | p. 1: Main residences on our land: 2. / p. 1: Counting this one, accessory dwellings will number 1. |
| VA-0035 | `covered_sqft` | called ambiguous | 1978.0 from “1,978 square feet” | ambiguous: conflicting: “1,978 square feet” and “3,120 sf” and “2,552 ft²” | p. 1: Seen from above, buildings take up 1,978 square feet of the ground. / p. 1: The land we own covers 3,120 sf. / p. 1: Taking every building and every floor, we reach 2,552 ft². |
| VA-0035 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “8 ft” | ambiguous: ambiguous: “8 ft” | p. 1: The closest corner comes within 8 ft of the side boundary. |
| VA-0036 | `lot_sqft` | called ambiguous | 3960.0 from “3960 ft²” | ambiguous: ambiguous: “3960 ft²” | p. 1: Land area … 3960 ft² |
| VA-0036 | `bedrooms` | called ambiguous | 0 from “0” | ambiguous: ambiguous: “0” | p. 1: Backyard home: bedrooms … 0 |
| VA-0036 | `covered_sqft` | called ambiguous | 1819.0 from “1819 square feet” | ambiguous: conflicting: “1819 square feet” and “2,772 sq. ft.” | p. 1: Roofed area on the lot … 1819 square feet / p. 1: Floor space, every building … 2,772 sq. ft. |
| VA-0036 | `height_ft` | called ambiguous | 16.0 from “16'” | ambiguous: ambiguous: “16'” | p. 1: Height of backyard home … 16' |
| VA-0036 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2.0 ft” | ambiguous: ambiguous: “2.0 ft” | p. 1: Side boundary at nearest … 2.0 ft |
| VA-0037 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “3” and “1” | p. 1: Counting this one, accessory dwellings will number 3. / p. 1: Main residences on our land: 1. |
| VA-0037 | `side_setback_narrowest_ft` | called ambiguous | 0.5 from “0.5 ft” | ambiguous: ambiguous: “0.5 ft” | p. 1: The closest corner comes within 0.5 ft of the side boundary. |
| VA-0038 | `lot_sqft` | called ambiguous | 5524.0 from “5,524 sf” | ambiguous: ambiguous: “5,524 sf” | p. 2: Land area … 5,524 sf |
| VA-0038 | `covered_sqft` | called ambiguous | 1981.0 from “1,981 SF” | ambiguous: conflicting: “1,981 SF” and “2,179 square feet” | p. 2: Roofed area on the lot … 1,981 SF / p. 2: Floor space, every building … 2,179 square feet |
| VA-0038 | `front_setback_ft` | called ambiguous | 40.0 from “40 feet” | ambiguous: ambiguous: “9'” | p. 2: Side boundary, typical distance … 9' |
| VA-0038 | `side_setback_average_ft` | called ambiguous | 9.0 from “9'” | ambiguous: ambiguous: “9'” and “7'-0"” | p. 2: Side boundary, typical distance … 9' / p. 2: Side boundary at nearest … 7'-0" |
| VA-0038 | `side_setback_narrowest_ft` | called ambiguous | 7.0 from “7'-0"” | ambiguous: ambiguous: “7'-0"” | p. 2: Side boundary at nearest … 7'-0" |
| VA-0039 | `main_homes` | called ambiguous | 2 from “2” | ambiguous: conflicting: “2” and “1” | p. 1: Main residences on our land: 2. / p. 1: Counting this one, accessory dwellings will number 1. |
| VA-0039 | `covered_sqft` | called ambiguous | 2149.0 from “2149 square feet” | ambiguous: conflicting: “6,480 to 6,540 square feet” and “2149 square feet” and “1,818 sq. ft.” | p. 1: The land we own covers 6,480 to 6,540 square feet. / p. 1: Seen from above, buildings take up 2149 square feet of the ground. / p. 1: Taking every building and every floor, we reach 1,818 sq. ft. |
| VA-0039 | `side_setback_narrowest_ft` | called ambiguous | 0.0 from “0 ft” | ambiguous: ambiguous: “0 ft” | p. 1: The closest corner comes within 0 ft of the side boundary. |
| VA-0040 | `lot_sqft` | called ambiguous | 8064.0 from “8,064 sq. ft.” | ambiguous: ambiguous: “8,064 sq. ft.” | p. 1: Land area … 8,064 sq. ft. |
| VA-0040 | `covered_sqft` | called ambiguous | 1141.0 from “1141 sq. ft.” | ambiguous: conflicting: “1141 sq. ft.” and “900 sq. ft.” | p. 1: Ground covered by buildings … 1141 sq. ft. / p. 1: All floors, all buildings … 900 sq. ft. |
| VA-0040 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2'” | ambiguous: ambiguous: “2'” | p. 1: Side boundary, closest point … 2' |
| VA-0041 | `covered_sqft` | called ambiguous | 1120.0 from “1120 sf” | ambiguous: conflicting: “8160 sf” and “1120 sf” and “1002 square feet” | p. 2: The land we own covers 8160 sf. / p. 2: Seen from above, buildings take up 1120 sf of the ground. / p. 2: Taking every building and every floor, we reach 1002 square feet. |
| VA-0041 | `side_setback_narrowest_ft` | called ambiguous | 2.5 from “2.5 feet” | ambiguous: ambiguous: “2.5 feet” | p. 2: The closest corner comes within 2.5 feet of the side boundary. |
| VA-0042 | `height_ft` | called ambiguous | 28.0 from “28.0 ft” | ambiguous: ambiguous: “28.0 ft” | p. 1: Height of backyard home … 28.0 ft |
| VA-0042 | `front_setback_ft` | called ambiguous | 14.0 from “14 ft” | ambiguous: ambiguous: “9'-0"” | p. 1: Side boundary, typical distance … 9'-0" |
| VA-0042 | `side_setback_average_ft` | called ambiguous | 9.0 from “9'-0"” | ambiguous: ambiguous: “9 ft” and “9'-0"” | p. 1: Side boundary at nearest … 9 ft / p. 1: Side boundary, typical distance … 9'-0" |
| VA-0042 | `side_setback_narrowest_ft` | called ambiguous | 9.0 from “9 ft” | ambiguous: ambiguous: “9 ft” | p. 1: Side boundary at nearest … 9 ft |
| VA-0043 | `covered_sqft` | called ambiguous | 1472.0 from “1,472 ft²” | ambiguous: conflicting: “1,472 ft²” and “0.150 acres” and “1,439 ft²” | p. 1: Seen from above, buildings take up 1,472 ft² of the ground. / p. 1: The land we own covers 0.150 acres. / p. 1: Taking every building and every floor, we reach 1,439 ft². |
| VA-0043 | `side_setback_narrowest_ft` | called ambiguous | 3.5 from “3.5 feet” | ambiguous: ambiguous: “3.5 feet” | p. 1: The closest corner comes within 3.5 feet of the side boundary. |
| VA-0044 | `bedrooms` | called ambiguous | 3 from “3” | ambiguous: ambiguous: “3” | p. 2: Backyard home: bedrooms … 3 |
| VA-0044 | `covered_sqft` | called ambiguous | 1639.0 from “1,639 square feet” | ambiguous: conflicting: “1,639 square feet” and “1516 sf” | p. 2: Roofed area on the lot … 1,639 square feet / p. 2: All floors, all buildings … 1516 sf |
| VA-0044 | `height_ft` | called ambiguous | 21.0 from “21 feet” | ambiguous: ambiguous: “21 feet” | p. 2: Height of backyard home … 21 feet |
| VA-0046 | `covered_sqft` | called ambiguous | 1677.0 from “1,677 sf” | ambiguous: conflicting: “1,677 sf” and “2346 square feet” | p. 1: Ground covered by buildings … 1,677 sf / p. 1: All floors, all buildings … 2346 square feet |
| VA-0046 | `side_setback_narrowest_ft` | called ambiguous | 2.5 from “2.5 feet” | ambiguous: ambiguous: “2.5 feet” | p. 1: Side boundary at nearest … 2.5 feet |
| VA-0047 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “1” and “2” | p. 1: Main residences on our land: 1. / p. 1: Counting this one, accessory dwellings will number 2. |
| VA-0047 | `side_setback_narrowest_ft` | called ambiguous | 1.5 from “1.5'” | ambiguous: ambiguous: “1.5'” | p. 1: The closest corner comes within 1.5' of the side boundary. |
| VA-0048 | `side_setback_narrowest_ft` | called ambiguous | 3.0 from “3.0 ft” | ambiguous: ambiguous: “3.0 ft” | p. 2: Side boundary, closest point … 3.0 ft |
| VA-0049 | `covered_sqft` | called ambiguous | 2345.0 from “2,345 ft²” | ambiguous: conflicting: “5085 sf” and “2,345 ft²” and “2,240 sf” and “5,085 sf” | p. 2: The land we own covers 5085 sf. / p. 2: Seen from above, buildings take up 2,345 ft² of the ground. / p. 2: Taking every building and every floor, we reach 2,240 sf. / p. 3: The land we own covers 5,085 sf. |
| VA-0049 | `side_setback_narrowest_ft` | called ambiguous | 4.0 from “4.0 ft” | ambiguous: ambiguous: “4.0 ft” | p. 2: The closest corner comes within 4.0 ft of the side boundary. |
| VA-0050 | `bedrooms` | called ambiguous | 0 from “0” | ambiguous: ambiguous: “0” | p. 1: Backyard home: bedrooms … 0 |
| VA-0050 | `covered_sqft` | called ambiguous | 1648.0 from “1,648 SF” | ambiguous: conflicting: “1,648 SF” and “1543 ft²” | p. 1: Ground covered by buildings … 1,648 SF / p. 1: All floors, all buildings … 1543 ft² |
| VA-0050 | `side_setback_narrowest_ft` | called ambiguous | 1.0 to 5.0 from “1 to 5 ft” | ambiguous: ambiguous: “1 to 5 ft” | p. 1: Side boundary, closest point … 1 to 5 ft |
| VA-0051 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “1” and “3” | p. 1: Main residences on our land: 1. / p. 1: Counting this one, accessory dwellings will number 3. |
| VA-0051 | `covered_sqft` | called ambiguous | 1736.0 from “1736 square feet” | ambiguous: conflicting: “7,020 SF” and “1736 square feet” and “2,765 square feet” | p. 1: The land we own covers 7,020 SF. / p. 1: Seen from above, buildings take up 1736 square feet of the ground. / p. 1: Taking every building and every floor, we reach 2,765 square feet. |
| VA-0051 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “8'” | ambiguous: ambiguous: “8'” | p. 1: The closest corner comes within 8' of the side boundary. |
| VA-0052 | `bedrooms` | called ambiguous | 0 from “0” | ambiguous: ambiguous: “0” | p. 1: Backyard home: bedrooms … 0 |
| VA-0052 | `covered_sqft` | called ambiguous | 2221.0 from “2,221 sf” | ambiguous: conflicting: “2,221 sf” and “3,660 to 3,680 sq. ft.” | p. 1: Ground covered by buildings … 2,221 sf / p. 1: All floors, all buildings … 3,660 to 3,680 sq. ft. |
| VA-0052 | `side_setback_average_ft` | called ambiguous | 7.0 from “7 ft” | ambiguous: ambiguous: “7 ft” and “7.0 ft” | p. 1: Side boundary, typical distance … 7 ft / p. 1: Side boundary, closest point … 7.0 ft |
| VA-0052 | `side_setback_narrowest_ft` | called ambiguous | 7.0 from “7.0 ft” | ambiguous: ambiguous: “7.0 ft” | p. 1: Side boundary, closest point … 7.0 ft |
| VA-0053 | `covered_sqft` | called ambiguous | 1837.0 from “1,837 SF” | ambiguous: conflicting: “5,920 sq. ft.” and “1,837 SF” and “roughly 1,599 square feet” | p. 1: The land we own covers 5,920 sq. ft. / p. 1: Seen from above, buildings take up 1,837 SF of the ground. / p. 1: Taking every building and every floor, we reach roughly 1,599 square feet. |
| VA-0053 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “96 in” | ambiguous: ambiguous: “96 in” | p. 1: The closest corner comes within 96 in of the side boundary. |
| VA-0054 | `lot_sqft` | called ambiguous | 4840.0 from “4,840 square feet” | ambiguous: ambiguous: “4,840 square feet” | p. 1: Land area … 4,840 square feet |
| VA-0054 | `side_setback_narrowest_ft` | called ambiguous | 1.0 from “1 feet” | ambiguous: ambiguous: “1 feet” | p. 1: Side boundary at nearest … 1 feet |
| VA-0055 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “1” and “2” | p. 1: Main residences on our land: 1. / p. 1: Counting this one, accessory dwellings will number 2. |
| VA-0056 | `lot_sqft` | called ambiguous | 5150.0 from “5,150 sf” | ambiguous: ambiguous: “5,150 sf” | p. 1: Land area … 5,150 sf |
| VA-0056 | `bedrooms` | called ambiguous | 4 from “4” | ambiguous: ambiguous: “4” | p. 1: Backyard home: bedrooms … 4 |
| VA-0056 | `covered_sqft` | called ambiguous | 1639.0 from “1639 ft²” | ambiguous: conflicting: “1639 ft²” and “1,986 SF” | p. 1: Roofed area on the lot … 1639 ft² / p. 1: All floors, all buildings … 1,986 SF |
| VA-0056 | `side_setback_narrowest_ft` | called ambiguous | 7.0 from “7'-0"” | ambiguous: ambiguous: “7'-0"” | p. 1: Side boundary at nearest … 7'-0" |
| VA-0057 | `covered_sqft` | called ambiguous | 1628.0 from “1,628 square feet” | ambiguous: conflicting: “3,953 SF” and “1,628 square feet” and “3,100 ft²” | p. 1: The land we own covers 3,953 SF. / p. 1: Seen from above, buildings take up 1,628 square feet of the ground. / p. 1: Taking every building and every floor, we reach 3,100 ft². |
| VA-0058 | `bedrooms` | called ambiguous | 3 from “3” | ambiguous: ambiguous: “3” | p. 1: Backyard home: bedrooms … 3 |
| VA-0058 | `covered_sqft` | called ambiguous | 1616.0 from “1,616 ft²” | ambiguous: conflicting: “1,616 ft²” and “2,568 ft²” | p. 1: Ground covered by buildings … 1,616 ft² / p. 1: All floors, all buildings … 2,568 ft² |
| VA-0058 | `side_setback_average_ft` | called ambiguous | 9.0 from “9'” | ambiguous: ambiguous: “9'” and “9 feet” | p. 1: Side boundary, typical distance … 9' / p. 1: Side boundary, closest point … 9 feet |
| VA-0058 | `side_setback_narrowest_ft` | called ambiguous | 9.0 from “9 feet” | ambiguous: ambiguous: “9 feet” | p. 1: Side boundary, closest point … 9 feet |
| VA-0059 | `covered_sqft` | called ambiguous | 1502.0 from “1,502 square feet” | ambiguous: conflicting: “6100 SF” and “1,502 square feet” and “2,238 SF” | p. 1: The land we own covers 6100 SF. / p. 1: Seen from above, buildings take up 1,502 square feet of the ground. / p. 1: Taking every building and every floor, we reach 2,238 SF. |
| VA-0059 | `side_setback_narrowest_ft` | called ambiguous | 8.0 from “8 feet” | ambiguous: ambiguous: “8 feet” | p. 1: The closest corner comes within 8 feet of the side boundary. |
| VA-0060 | `bedrooms` | called ambiguous | 1 from “1” | ambiguous: ambiguous: “1” | p. 1: Backyard home: bedrooms … 1 |
| VA-0060 | `covered_sqft` | called ambiguous | 1900.0 from “1900 ft²” | ambiguous: conflicting: “1900 ft²” and “1,504 sf” | p. 1: Ground covered by buildings … 1900 ft² / p. 1: Floor space, every building … 1,504 sf |
| VA-0060 | `height_ft` | called ambiguous | 28.5 from “28.5 feet” | ambiguous: ambiguous: “28.5 feet” | p. 1: Height of backyard home … 28.5 feet |
| VA-0060 | `side_setback_narrowest_ft` | called ambiguous | 7.5 from “7.5 ft” | ambiguous: ambiguous: “7.5 ft” | p. 1: Side boundary, closest point … 7.5 ft |
| VA-0061 | `main_homes` | called ambiguous | 1 from “1” | ambiguous: conflicting: “3” and “1” | p. 2: Counting this one, accessory dwellings will number 3. / p. 2: Main residences on our land: 1. |
| VA-0061 | `covered_sqft` | called ambiguous | 2223.0 from “roughly 2223 sq. ft.” | ambiguous: conflicting: “4,850 sf” and “roughly 2223 sq. ft.” and “2048 sf” | p. 2: The land we own covers 4,850 sf. / p. 2: Seen from above, buildings take up roughly 2223 sq. ft. of the ground. / p. 2: Taking every building and every floor, we reach 2048 sf. |
| VA-0061 | `side_setback_narrowest_ft` | called ambiguous | 0.0 from “0'” | ambiguous: ambiguous: “0'” | p. 2: The closest corner comes within 0' of the side boundary. |
| VA-0062 | `covered_sqft` | called ambiguous | 1373.0 from “1,373 square feet” | ambiguous: conflicting: “1,373 square feet” and “1110 sf” | p. 1: Ground covered by buildings … 1,373 square feet / p. 1: Floor space, every building … 1110 sf |
| VA-0062 | `height_ft` | called ambiguous | 13.0 from “13'” | ambiguous: ambiguous: “13'” | p. 1: Height of backyard home … 13' |
| VA-0062 | `side_setback_average_ft` | called ambiguous | 2.0 from “2'” | ambiguous: ambiguous: “2'” | p. 1: Side boundary at nearest … 2' / p. 1: Side boundary, typical distance … 2' |
| VA-0062 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2'” | ambiguous: ambiguous: “2'” | p. 1: Side boundary at nearest … 2' |
| VA-0063 | `covered_sqft` | called ambiguous | 2327.0 from “~2,327 sq. ft.” | ambiguous: conflicting: “5,727 ft²” and “2550 SF” | p. 1: The land we own covers 5,727 ft². / p. 1: Taking every building and every floor, we reach 2550 SF. |
| VA-0064 | `covered_sqft` | called ambiguous | 1636.0 from “1,636 square feet” | ambiguous: conflicting: “1,636 square feet” and “1,599 square feet” | p. 1: Roofed area on the lot … 1,636 square feet / p. 1: All floors, all buildings … 1,599 square feet |
| VA-0064 | `height_ft` | called ambiguous | 35.0 from “35.0 ft” | ambiguous: ambiguous: “35.0 ft” | p. 1: Height of backyard home … 35.0 ft |
| VA-0064 | `side_setback_average_ft` | called ambiguous | 1.5 from “1.5 ft” | ambiguous: ambiguous: “1.5 ft” and “1.0 ft” | p. 1: Side boundary, typical distance … 1.5 ft / p. 1: Side boundary, closest point … 1.0 ft |
| VA-0064 | `side_setback_narrowest_ft` | called ambiguous | 1.0 from “1.0 ft” | ambiguous: ambiguous: “1.0 ft” | p. 1: Side boundary, closest point … 1.0 ft |
| VA-0065 | `covered_sqft` | called ambiguous | 2116.0 from “2116 sf” and “2,116 SF” | ambiguous: conflicting: “2116 sf” and “1,963 sf” and “2,116 SF” | p. 1: Seen from above, buildings take up 2116 sf of the ground. / p. 1: Taking every building and every floor, we reach 1,963 sf. / p. 2: Seen from above, buildings take up 2,116 SF of the ground. |
| VA-0065 | `side_setback_narrowest_ft` | called ambiguous | 9.0 from “9 feet” | ambiguous: ambiguous: “9 feet” | p. 1: The closest corner comes within 9 feet of the side boundary. |
| VA-0066 | `lot_sqft` | called ambiguous | 7277.0 from “7,277 ft²” | ambiguous: ambiguous: “7,277 ft²” | p. 1: Land area … 7,277 ft² |
| VA-0066 | `covered_sqft` | called ambiguous | 1833.0 from “1,833 sf” | ambiguous: conflicting: “1,833 sf” and “1,669 SF” | p. 1: Ground covered by buildings … 1,833 sf / p. 1: All floors, all buildings … 1,669 SF |
| VA-0066 | `side_setback_narrowest_ft` | called ambiguous | 4.0 from “4 ft” | ambiguous: ambiguous: “4 ft” | p. 1: Side boundary at nearest … 4 ft |
| VA-0067 | `covered_sqft` | called ambiguous | 2161.0 from “2161 ft²” | ambiguous: conflicting: “2750 sq. ft.” and “2161 ft²” and “3,711 sf” | p. 1: The land we own covers 2750 sq. ft. / p. 1: Seen from above, buildings take up 2161 ft² of the ground. / p. 1: Taking every building and every floor, we reach 3,711 sf. |
| VA-0067 | `side_setback_narrowest_ft` | called ambiguous | 9.0 from “9'-0"” | ambiguous: ambiguous: “9'-0"” | p. 1: The closest corner comes within 9'-0" of the side boundary. |
| VA-0068 | `lot_sqft` | called ambiguous | 4680.0 from “4,680 sf” | ambiguous: ambiguous: “4,680 sf” | p. 1: Land area … 4,680 sf |
| VA-0068 | `side_setback_narrowest_ft` | called ambiguous | 1.5 from “1.5 ft” | ambiguous: ambiguous: “1.5 ft” | p. 1: Side boundary at nearest … 1.5 ft |
| VA-0069 | `covered_sqft` | called ambiguous | 2578.0 from “2,578 sf” | ambiguous: conflicting: “3886 ft²” and “2,578 sf” and “3,458 sf” | p. 1: The land we own covers 3886 ft². / p. 1: Seen from above, buildings take up 2,578 sf of the ground. / p. 1: Taking every building and every floor, we reach 3,458 sf. |
| VA-0069 | `side_setback_narrowest_ft` | called ambiguous | 2.0 from “2'-0"” | ambiguous: ambiguous: “2'-0"” | p. 1: The closest corner comes within 2'-0" of the side boundary. |
| VA-0070 | `bedrooms` | called ambiguous | 1 from “1” | ambiguous: ambiguous: “1” | p. 1: Backyard home: bedrooms … 1 |
| VA-0070 | `height_ft` | called ambiguous | 39.0 from “39.0 ft” | ambiguous: ambiguous: “39.0 ft” | p. 1: Height of backyard home … 39.0 ft |
| VA-0070 | `side_setback_narrowest_ft` | called ambiguous | 5.5 from “5'-6"” | ambiguous: ambiguous: “5'-6"” | p. 1: Side boundary, closest point … 5'-6" |
| VA-0071 | `covered_sqft` | called ambiguous | 1744.0 from “1,744 SF” | ambiguous: conflicting: “6525 sf” and “1,744 SF” and “3136 sq. ft.” | p. 1: The land we own covers 6525 sf. / p. 1: Seen from above, buildings take up 1,744 SF of the ground. / p. 1: Taking every building and every floor, we reach 3136 sq. ft. |
| VA-0071 | `side_setback_narrowest_ft` | called ambiguous | 4.0 from “4'” | ambiguous: ambiguous: “4'” | p. 1: The closest corner comes within 4' of the side boundary. |
| VA-0072 | `lot_sqft` | called ambiguous | 4680.0 from “4,680 sf” | ambiguous: ambiguous: “4,680 sf” | p. 2: Land area … 4,680 sf |
| VA-0072 | `bedrooms` | called ambiguous | 2 from “2” | ambiguous: ambiguous: “2” | p. 2: Backyard home: bedrooms … 2 |
| VA-0072 | `covered_sqft` | called ambiguous | 1765.0 from “1,765 SF” | ambiguous: conflicting: “1,765 SF” and “3,152 ft²” | p. 2: Roofed area on the lot … 1,765 SF / p. 2: Floor space, every building … 3,152 ft² |
| VA-0072 | `height_ft` | called ambiguous | 19.0 from “19 feet” | ambiguous: ambiguous: “19 feet” | p. 2: Height of backyard home … 19 feet |
| VA-0072 | `front_setback_ft` | called ambiguous | 19.5 from “234 in.” | ambiguous: ambiguous: “10.0 ft” | p. 2: Side boundary, typical distance … 10.0 ft |

And 1108 more.
