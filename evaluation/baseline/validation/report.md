# Score of “fixed patterns 1” on validation

Made by `python -m evaluation.score --split validation`. Do not edit it.
[docs/baseline.md](../../../docs/baseline.md) explains every number.

The unit is one field of one document. All documents are made up.

| Measure | All 200 PDFs | Without failed PDFs |
| --- | --- | --- |
| Right result, all fields | 94.8% (3035/3200) | 99.8% (3034/3040) |
| Same words and value | 95.3% (2674/2806) | 99.9% (2674/2676) |
| Same value after changing units | 95.3% (2674/2806) | 99.9% (2674/2676) |
| Precision | 100.0% (2674/2674) | 100.0% (2674/2674) |
| Recall | 95.3% (2674/2806) | 99.9% (2674/2676) |
| Missing fields recognised | 92.5% (319/345) | 99.7% (319/320) |
| False values | 0.0% (0/345) | 0.0% (0/320) |
| Unclear fields flagged | 85.7% (42/49) | 93.2% (41/44) |
| F1 | 0.976 | 1.000 |
| Said ambiguous | 33 | 33 |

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
| `lot_sqft` | 95.0% (190/200) | 94.9% (167/176) | 94.9% (167/176) | 100.0% (167/167) | 0.974 | 9 missed, 1 false alarm |
| `main_homes` | 95.0% (190/200) | 95.5% (171/179) | 95.5% (171/179) | 100.0% (171/171) | 0.977 | 8 missed, 2 false alarm |
| `adus` | 94.5% (189/200) | 94.2% (162/172) | 94.2% (162/172) | 100.0% (162/162) | 0.970 | 10 missed, 1 false alarm |
| `bedrooms` | 94.0% (188/200) | 94.6% (159/168) | 94.6% (159/168) | 100.0% (159/159) | 0.973 | 9 missed, 2 false alarm, 1 unclear not noticed |
| `cottage_sqft` | 95.0% (190/200) | 95.0% (170/179) | 95.0% (170/179) | 100.0% (170/170) | 0.974 | 9 missed, 1 false alarm |
| `total_floor_sqft` | 95.0% (190/200) | 96.0% (167/174) | 96.0% (167/174) | 100.0% (167/167) | 0.980 | 7 missed, 3 false alarm |
| `covered_sqft` | 94.5% (189/200) | 96.1% (172/179) | 96.1% (172/179) | 100.0% (172/172) | 0.980 | 7 missed, 3 false alarm, 1 unclear not noticed |
| `height_ft` | 95.0% (190/200) | 94.9% (169/178) | 94.9% (169/178) | 100.0% (169/169) | 0.974 | 9 missed, 1 false alarm |
| `roof_rise_per_12` | 95.5% (191/200) | 95.5% (169/177) | 95.5% (169/177) | 100.0% (169/169) | 0.977 | 8 missed, 1 false alarm |
| `front_setback_ft` | 95.0% (190/200) | 97.2% (171/176) | 97.2% (171/176) | 100.0% (171/171) | 0.986 | 5 missed, 3 false alarm, 2 unclear not noticed |
| `side_setback_average_ft` | 95.0% (190/200) | 95.7% (155/162) | 95.7% (155/162) | 100.0% (155/155) | 0.978 | 7 missed, 2 false alarm, 1 unclear not noticed |
| `side_setback_narrowest_ft` | 94.5% (189/200) | 95.6% (174/182) | 95.6% (174/182) | 100.0% (174/174) | 0.978 | 8 missed, 1 false alarm, 2 unclear not noticed |
| `rear_setback_ft` | 94.5% (189/200) | 94.3% (166/176) | 94.3% (166/176) | 100.0% (166/166) | 0.971 | 10 missed, 1 false alarm |
| `rear_on_alley` | 95.0% (190/200) | 94.4% (168/178) | 94.4% (168/178) | 100.0% (168/168) | 0.971 | 10 missed |
| `building_gap_ft` | 95.0% (190/200) | 96.0% (170/177) | 96.0% (170/177) | 100.0% (170/170) | 0.980 | 7 missed, 3 false alarm |

## By document

| PDF | Layout | Harder because of | Right result | Same value | Mistakes |
| --- | --- | --- | --- | --- | --- |
| VA-0001 | memo | missing fields, repeated values, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/14) | 14 missed, 2 false alarm |
| VA-0002 | leaders | illegible value | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0003 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0004 | leaders | – | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0005 | memo | missing fields | 100.0% (16/16) | 100.0% (10/10) | none |
| VA-0006 | leaders | missing fields, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0007 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0008 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0009 | memo | missing fields, repeated values | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0010 | leaders | missing fields, repeated values, scanned page | 0.0% (0/16) | 0.0% (0/13) | 13 missed, 3 false alarm |
| VA-0011 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0012 | leaders | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0013 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0014 | leaders | missing fields, conflicting values, misspelled label | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0015 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0016 | leaders | missing fields, repeated values, ambiguous label | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0017 | memo | missing fields, approximate value, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0018 | leaders | missing fields, repeated values, range, scanned page | 0.0% (0/16) | 0.0% (0/11) | 11 missed, 5 false alarm |
| VA-0019 | memo | missing fields, repeated values, range, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0020 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0021 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0022 | leaders | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0023 | memo | missing fields, repeated values, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0024 | leaders | missing fields, approximate value, competing numbers | 100.0% (16/16) | 100.0% (11/11) | none |
| VA-0025 | memo | missing fields, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0026 | leaders | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0027 | memo | missing fields, repeated values, illegible value, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0028 | leaders | missing fields, repeated values, approximate value, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0029 | memo | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0030 | leaders | missing fields, misspelled label | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0031 | memo | – | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0032 | leaders | – | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0033 | memo | missing fields, repeated values, approximate value, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0034 | leaders | missing fields, conflicting values, illegible value | 93.8% (15/16) | 100.0% (10/10) | 1 false alarm |
| VA-0035 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0036 | leaders | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0037 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0038 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0039 | memo | missing fields, range, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0040 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0041 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0042 | leaders | missing fields | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0043 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0044 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0045 | memo | missing fields, repeated values, conflicting values, scanned page | 0.0% (0/16) | 0.0% (0/12) | 12 missed, 3 false alarm, 1 unclear not noticed |
| VA-0046 | leaders | missing fields, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0047 | memo | missing fields, conflicting values, ambiguous label, competing numbers | 100.0% (16/16) | 100.0% (11/11) | none |
| VA-0048 | leaders | missing fields, repeated values | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0049 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0050 | leaders | range, competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0051 | memo | range | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0052 | leaders | missing fields, approximate value, range, illegible value, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0053 | memo | missing fields, approximate value, conflicting values, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0054 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0055 | memo | missing fields, conflicting values, competing numbers | 100.0% (16/16) | 100.0% (11/11) | none |
| VA-0056 | leaders | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0057 | memo | missing fields, illegible value, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0058 | leaders | missing fields, approximate value | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0059 | memo | missing fields, ambiguous label, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0060 | leaders | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0061 | memo | missing fields, repeated values, approximate value, ambiguous label, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0062 | leaders | missing fields, conflicting values | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0063 | memo | missing fields, approximate value, misspelled label | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0064 | leaders | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0065 | memo | missing fields, repeated values, range | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0066 | leaders | – | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0067 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0068 | leaders | missing fields, illegible value, competing numbers | 93.8% (15/16) | 100.0% (11/11) | 1 unclear not noticed |
| VA-0069 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0070 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (11/11) | none |
| VA-0071 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0072 | leaders | – | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0073 | memo | missing fields, repeated values | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0074 | leaders | missing fields, repeated values, approximate value, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0075 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0076 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0077 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0078 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0079 | memo | missing fields, repeated values, approximate value, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0080 | leaders | missing fields, repeated values, ambiguous label, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0081 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0082 | leaders | repeated values, conflicting values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0083 | memo | missing fields, range, conflicting values | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0084 | leaders | missing fields, repeated values | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0085 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0086 | leaders | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0087 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0088 | leaders | missing fields, repeated values, conflicting values, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0089 | memo | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0090 | leaders | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0091 | memo | missing fields, repeated values, misspelled label | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0092 | leaders | missing fields | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0093 | memo | repeated values, competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0094 | leaders | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0095 | memo | missing fields, range | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0096 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0097 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0098 | leaders | missing fields, range, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0099 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0100 | leaders | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0101 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0102 | leaders | missing fields, approximate value, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0103 | memo | missing fields, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0104 | leaders | missing fields, approximate value, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0105 | memo | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0106 | leaders | missing fields | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0107 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0108 | leaders | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0109 | memo | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0110 | leaders | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0111 | memo | missing fields, range, ambiguous label, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0112 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0113 | memo | – | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0114 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0115 | memo | missing fields, repeated values, range, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0116 | leaders | missing fields | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0117 | memo | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0118 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0119 | memo | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0120 | leaders | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0121 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0122 | leaders | conflicting values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0123 | memo | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0124 | leaders | missing fields, repeated values, range, ambiguous label, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0125 | memo | missing fields, conflicting values, ambiguous label, illegible value | 93.8% (15/16) | 100.0% (11/11) | 1 unclear not noticed |
| VA-0126 | leaders | missing fields, illegible value, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0127 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0128 | leaders | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0129 | memo | missing fields | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0130 | leaders | missing fields, range, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0131 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0132 | leaders | missing fields, repeated values, approximate value | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0133 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0134 | leaders | competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0135 | memo | missing fields, approximate value, scanned page | 0.0% (0/16) | 0.0% (0/14) | 14 missed, 2 false alarm |
| VA-0136 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (11/11) | none |
| VA-0137 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0138 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0139 | memo | missing fields, approximate value, misspelled label, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/12) | 12 missed, 4 false alarm |
| VA-0140 | leaders | missing fields, ambiguous label, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0141 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0142 | leaders | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0143 | memo | missing fields | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0144 | leaders | repeated values | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0145 | memo | range | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0146 | leaders | missing fields, conflicting values, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0147 | memo | missing fields | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0148 | leaders | missing fields, range, scanned page | 0.0% (0/16) | 0.0% (0/15) | 15 missed, 1 false alarm |
| VA-0149 | memo | repeated values, range, competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0150 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0151 | memo | missing fields, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0152 | leaders | missing fields, approximate value, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0153 | memo | missing fields, approximate value, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0154 | leaders | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0155 | memo | missing fields, illegible value, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0156 | leaders | missing fields, ambiguous label, illegible value, scanned page | 6.2% (1/16) | 0.0% (0/10) | 10 missed, 2 false alarm, 3 unclear not noticed |
| VA-0157 | memo | missing fields, approximate value | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0158 | leaders | missing fields, repeated values, approximate value, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0159 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0160 | leaders | missing fields, repeated values, conflicting values, illegible value | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0161 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0162 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0163 | memo | missing fields, repeated values, approximate value | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0164 | leaders | missing fields, repeated values | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0165 | memo | missing fields, repeated values | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0166 | leaders | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0167 | memo | repeated values, misspelled label, competing numbers | 93.8% (15/16) | 93.8% (15/16) | 1 missed |
| VA-0168 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0169 | memo | – | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0170 | leaders | missing fields, repeated values | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0171 | memo | missing fields | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0172 | leaders | missing fields, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0173 | memo | missing fields, illegible value, competing numbers | 93.8% (15/16) | 100.0% (12/12) | 1 unclear not noticed |
| VA-0174 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0175 | memo | approximate value, competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0176 | leaders | missing fields, approximate value | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0177 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0178 | leaders | – | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0179 | memo | missing fields, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0180 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0181 | memo | missing fields | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0182 | leaders | missing fields, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0183 | memo | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0184 | leaders | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (13/13) | none |
| VA-0185 | memo | missing fields, repeated values, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0186 | leaders | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0187 | memo | missing fields, ambiguous label, competing numbers | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0188 | leaders | missing fields | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0189 | memo | approximate value, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/16) | 16 missed |
| VA-0190 | leaders | missing fields, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0191 | memo | missing fields, repeated values | 100.0% (16/16) | 100.0% (12/12) | none |
| VA-0192 | leaders | missing fields, approximate value, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0193 | memo | missing fields, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (14/14) | none |
| VA-0194 | leaders | missing fields, repeated values, range | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0195 | memo | misspelled label, competing numbers | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0196 | leaders | missing fields, misspelled label, competing numbers | 93.8% (15/16) | 92.3% (12/13) | 1 missed |
| VA-0197 | memo | – | 100.0% (16/16) | 100.0% (16/16) | none |
| VA-0198 | leaders | missing fields, range, misspelled label, competing numbers | 100.0% (16/16) | 100.0% (15/15) | none |
| VA-0199 | memo | missing fields, competing numbers, scanned page | 0.0% (0/16) | 0.0% (0/13) | 13 missed, 3 false alarm |
| VA-0200 | leaders | missing fields | 100.0% (16/16) | 100.0% (14/14) | none |

## Every mistake, worst first

Fields of a failed PDF are left out here.

| PDF | Field | Result | Right answer | Reader | Evidence |
| --- | --- | --- | --- | --- | --- |
| VA-0034 | `rear_setback_ft` | false alarm | not in the document | unsupported: The label is there, but no value could be read beside it: Back boundary meets an alley ...................................................................................................... | – |
| VA-0167 | `bedrooms` | missed | 2 from “2” | not found: not in the document | – |
| VA-0196 | `adus` | missed | 2 from “2” | not found: not in the document | – |
| VA-0068 | `bedrooms` | unclear not noticed | there, but unreadable | not found: not in the document | – |
| VA-0125 | `side_setback_narrowest_ft` | unclear not noticed | there, but unreadable | not found: not in the document | – |
| VA-0173 | `covered_sqft` | unclear not noticed | there, but unreadable | not found: not in the document | – |
