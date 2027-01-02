# Do the ten limits match the city's rules?

| Question | Status |
| --- | --- |
| Do the limits match Ordinance 127376, which wrote these rules? | **Verified.** All ten do |
| Did a later ordinance change them? | **None found** in 194 ordinances, up to 1 December 2026 |
| Ordinance 127531 | **Not verified.** The city has no record of it. It was [probably a vetoed bill](#later-ordinances) |
| Ordinances passed after 1 December 2026 | **Titles only,** for 127572 to 127581. No title names zoning setbacks, but the text is unread |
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
| Front setback | 23.44.090 | 64 | 15 ft with one or two homes, 10 ft with three or more | Yes. [Queen Anne Boulevard](#queen-anne-boulevard) has its own rule and goes to a person |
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

Table A for 23.44.090, footnote 2 (page 64), has another front setback for "lots abutting landmark public
right-of-way on Queen Anne Boulevard":

- 20 feet, or the average of the front setbacks on the lots next to it, whichever is less.
- On a slope of more than 35 percent: 20 feet less one foot for each percent above 35, or that average, whichever
  is less.

**Zonara does not work out this setback. It sends these lots to a person**, as it does for a shoreline lot. The user has
to tick the box for it. Zonara does not find it from an address or a PDF, and the site says so. Without the tick, the usual
15 or 10 feet are used, which can pass a cottage that is too close to the street.

The boulevard is a loop of streets on Queen Anne Hill. The city's
[landmark designation of 1979](https://www.seattle.gov/documents/Departments/Neighborhoods/HistoricPreservation/Landmarks/RelatedDocuments/queen-anne-blvd-designation-nomination.pdf)
(report LPB-123/79, "Legal Description") lists it in 23 parts:

1. W. Highland, from 7th Ave W east to the triangle at Highland Drive, Prospect and 1st Ave N
2. 1st Ave N, from that triangle to Prospect
3. Prospect St, to Bigelow Ave N
4. Bigelow Ave N, from Prospect to Wheeler
5. Wheeler St, from Bigelow to Nob Hill Ave N
6. Nob Hill Ave N, from Wheeler to McGraw
7. W. McGraw St, from Nob Hill Ave N west to McGraw Place
8. McGraw Place, to Smith St
9. W. Smith St, from McGraw Place to W. McGraw Place
10. W. McGraw Place (eastern part), from Smith to W. McGraw St
11. W. McGraw St, between the two parts of W. McGraw Place
12. W. McGraw Place (western part), to 5th Ave W
13. 5th Ave W, to W. Raye
14. W. Raye St, from 5th to 8th Ave W
15. 8th Ave W, from Raye to W. Fulton
16. W. Fulton St, from 8th to 10th Ave W
17. 10th Ave W, from Fulton to W. Wheeler
18. W. Wheeler St, from 10th to 8th Ave W
19. 8th Ave W, from Wheeler to W. McGraw
20. W. McGraw St, from 8th to 7th Ave W
21. 7th Ave W, from McGraw to W. Blaine
22. W. Blaine St, from 7th to 8th Ave W
23. 8th Ave W, from Blaine to W. Lee, then southeast to 7th Ave W and W. Highland. The city's map calls part of
    this 8th Pl W

We found no official list of the lots beside it. Two questions are open for the city: whether a lot counts when only its
side or rear touches the boulevard, and how the neighbors' average is worked out, for example beside an empty lot.

## Corner lots

On a lot with more than one street that is not a through lot, the front lot line is "a lot line determined by the
Director based on the existing pattern of lots and buildings on the block" (23.84A.024, page 306). So the city
chooses the front, not the owner. Measuring from the other street can make the front, side and rear answers wrong.

**Zonara sends a corner lot to a person until the city has confirmed which street is the front.** An owner who has that
answer leaves the box empty and measures from that street. Zonara does not recognize a corner lot from an address or a
PDF, so the user has to tick it.

## Street improvements, Chapter 23.53

Section 23.44.090.C says that Chapter 23.53 can require more setbacks. Zonara does not check that chapter.

- **A cottage alone is very likely exempt from its street setbacks.** Section 23.53.003 says that "no public street
  improvements, other than public street improvements required by state or federal law, shall be required as a
  condition of permitting accessory dwelling units"
  ([Ordinance 127211](https://clerk.seattle.gov/~archives/Ordinances/Ord_127211.pdf), page 40). It does not name
  setbacks, so the permit department should confirm this.
- **An easement can matter.** Where a vehicle access easement serves ten or more homes, no detached home may be closer
  than 5 feet to it (23.53.025.C.6, Ordinance 127376, page 203). Zonara does not ask about this rare case.

## Later ordinances

The City Clerk keeps each ordinance as a PDF. We opened 194 of the 195 from number 127377 to 127571. The last was
passed on 1 December 2026. We searched their text for these sections, also when a line break splits the number:

`23.42.022`, `23.44.050`, `23.44.060`, `23.44.070`, `23.44.080`, `23.44.090` and `23.44.100`

None of the 194 mentions any of them. What the search leaves open:

- **127531 is not verified, but it is probably not a law.** Neither the archive nor the Council's records have it. Every
  bill that the Council passed on 20 and 26 October 2026 has a number, except
  [CB 121283](https://seattle.legistar.com/LegislationDetail.aspx?ID=8175171&GUID=7BC3D1EE-57AC-44FB-8C91-F5D200FC677F).
  That bill is about permits for motor homes and changes only the Traffic Code. The Mayor vetoed it, and the
  Council upheld the veto on 12 November. The city does not say that 127531 was its number. That is our conclusion.
- **127572 to 127581 were checked by title only.** Their text was not in the archive on 1 January 2027. The
  [Council's records](https://seattle.legistar.com/Legislation.aspx) show claims, a transit tax, the Hearing Examiner,
  two landmarks, City jobs and pay, and commercial leases. No title names zoning setbacks.
- 127379 is a scan. We read all eight pages. It is about the Ethics Code and political consultants.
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

It would also let the owner of a corner lot choose the front, with limits.

If it passes, check the rules again.
