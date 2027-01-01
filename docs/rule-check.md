# Do the ten limits match the city's rules?

| Question | Status |
| --- | --- |
| Do the limits match Ordinance 127376, which wrote these rules? | **Verified.** All ten do |
| Did a later ordinance change them? | **None found** in 194 ordinances, up to 1 December 2026 |
| Ordinance 127531 | **Not verified.** It is missing from the city's archive |
| Ordinances passed after 1 December 2026, or numbered above 127571 | **Not verified** |
| The city's online code | **Not verified.** No person has compared it yet |

So this page does not say that the limits are current law. Every rule keeps `checked_against_code: false` until a
person has compared it with the online code.

An AI model read the city's own documents for this on 30 December 2026 and again on 1 January 2027, not a person.
This is not legal advice.

## Each limit

Pages are those of [Ordinance 127376](https://clerk.seattle.gov/~archives/Ordinances/Ord_127376.pdf).

| Rule | Section | Page | What the ordinance says | Match |
| --- | --- | --- | --- | --- |
| Number of ADUs | 23.42.022.C | 26 | No more than two on a lot | Yes |
| Cottage size | 23.42.022.G | 26 | 1,000 sq ft with up to two bedrooms, 1,200 with three or more | Yes |
| Density | 23.44.060 | 51, 52, 54 | One home per 1,250 sq ft. A fraction over 0.85 counts as one more. Up to four homes on a lot under 5,000 sq ft | Yes |
| Floor area ratio | 23.44.050 | 49 | 0.6, 0.8, 1.0 or 1.6, by lot area per home. At least 2,500 sq ft on a lot under 5,000 sq ft | Yes |
| Height | 23.44.070 | 55, 57 | 32 ft, and 5 ft more for the ridge of a roof of at least 4:12 | Yes |
| Lot coverage | 23.44.080 | 62 | 50% | Yes |
| Front setback | 23.44.090 | 64 | 15 ft with one or two homes, 10 ft with three or more | Yes, except on [Queen Anne Boulevard](#queen-anne-boulevard) |
| Side setback | 23.44.090 | 64 | 5 ft on average, 3 ft at least | Yes |
| Rear setback | 23.44.090 | 65 | 5 ft for an ADU, none on an alley | Yes |
| Gap between buildings | 23.44.100.A | 72 | 5 ft | Yes |

A script also found all ten quotes word for word on the pages that the rule file names. The city's
[summary of January 2026](https://www.seattle.gov/documents/departments/opcd/seattleplan/oneseattleplanupdatednrzonestandardsjanuary2026.pdf)
gives the same numbers for density, floor area, height, setbacks, the gap and lot coverage.

**The start date** was taken from an architect's guide. The introduction of a city draft also says 21 January 2026
([page 1](https://www.seattle.gov/documents/Departments/OPCD/SeattlePlan/StateZoning%20ComplianceCleanUpSEPADRAFTOrdinance.pdf)).
The draft is not law, but that line is the city's own account of what had already happened.

## Queen Anne Boulevard

**Zonara does not know this exception, and its answer about the front setback can be wrong there.**

Table A for 23.44.090, footnote 2 (page 64), has another front setback for "lots abutting landmark public
right-of-way on Queen Anne Boulevard":

- 20 feet, or the average of the front setbacks on the lots next to it, whichever is less.
- On a slope of more than 35 percent: 20 feet less one foot for each percent above 35, or that average, whichever
  is less.

| Smallest front setback there | What Zonara does |
| --- | --- |
| More than its usual 15 or 10 feet, for example 20 | It can **pass a cottage that is too close to the street** |
| Less than its usual 15 or 10 feet, because the neighbors are close to the street | It can report a problem where there is none |

The boulevard is not one street. It is a loop of several streets on Queen Anne Hill, about three and a half miles
long ([Queen Anne Historical Society](https://www.qahistory.org/articles/boulevard)), and a city landmark since 1979
(report LPB 123/79, named in a
[city staff report](https://www.seattle.gov/documents/departments/neighborhoods/historicpreservation/landmarks/landmarkspreservationboard/meetingdocuments/lpb070622_qab_sr.pdf)).
We did not find an official list of the lots beside it. Someone with a lot there should ask the city.

Nothing was changed in the checks. A fix would send such a lot to a person, as for a shoreline lot. It needs a
new special case, and `tests/test_testset.py` ties the list of special cases to the made-up applications, so it
is a decision for the owner of the project.

## Later ordinances

The City Clerk keeps each ordinance as a PDF. We opened 194 of the 195 from number 127377 to 127571. The last was
passed on 1 December 2026. We searched their text for these sections, also when a line break splits the number:

`23.42.022`, `23.44.050`, `23.44.060`, `23.44.070`, `23.44.080`, `23.44.090` and `23.44.100`

None of the 194 mentions any of them. What the search leaves open:

- **127531 is not verified.** The archive answers "not found". The ordinances before and after it were passed on
  20 and 26 October 2026. We do not know what it is about.
- **Anything after 1 December 2026 is not verified.** Number 127572 was not in the archive on 1 January 2027.
- 127379 is a scan. We read only its first page, which says that it is about the Ethics Code.
- 127445 mentions the whole Chapter 23.44. It frees some conversions of existing buildings to homes from that
  chapter. Zonara sends every conversion to a person, so the ten checks do not depend on it.
- 127401, 127447 and 127529 change definitions in Chapter 23.84A. The changed words are about detention centers,
  data centers, recreational vehicles, storage and parking.

## The online code

The city's code is on [Municode](https://library.municode.com/wa/seattle/codes/municipal_code). That website
refuses automated visitors, so a person has to open it. A
[copy by another company](https://www.zoneomics.com/code/seattle-WA/chapter_7) names only Ordinance 127376 in the
history of sections 23.44.050 to 23.44.100. That agrees with the search, but it is not an official source.

To confirm a rule, open its section there, compare each number in the table above, and look at the history line
at the end of the section. It should name Ordinance 127376 and nothing later. Then set
`checked_against_code: true` for that rule.

## A draft that is not law

In October 2026 the city published a
[draft to clean up these rules](https://www.seattle.gov/documents/Departments/OPCD/SeattlePlan/StateZoning%20ComplianceCleanUpSEPADRAFTOrdinance.pdf).
It is marked "SEPA DRAFT" and has no ordinance number. We found no sign that it has been passed. **Zonara does not use
any rule from it.** It keeps the ten limits, but it would add two choices:

- a front setback equal to the average of the two neighbors, on a lot that is not on a corner
- a home closer to the side lot line, if the neighbor records an easement

If it passes, check the rules again.
