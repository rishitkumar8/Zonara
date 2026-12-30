# Do the ten limits match the city's rules?

**In short:** all ten limits match Ordinance 127376, which wrote these rules. None of the 194 later ordinances
that we could open changes them. **A person has not compared them with the city's online code yet**, so every
rule still has `checked_against_code: false`.

An AI model read the city's own documents for this on 30 December 2026, not a person. This is not legal advice.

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
| Front setback | 23.44.090 | 64 | 15 ft with one or two homes, 10 ft with three or more | Yes, except on Queen Anne Boulevard |
| Side setback | 23.44.090 | 64 | 5 ft on average, 3 ft at least | Yes |
| Rear setback | 23.44.090 | 65 | 5 ft for an ADU, none on an alley | Yes |
| Gap between buildings | 23.44.100.A | 72 | 5 ft | Yes |

A script also found all ten quotes word for word on the pages that the rule file names. The city's
[summary of January 2026](https://www.seattle.gov/documents/departments/opcd/seattleplan/oneseattleplanupdatednrzonestandardsjanuary2026.pdf)
gives the same numbers for density, floor area, height, setbacks, the gap and lot coverage.

**One case that Zonara does not know:** a lot on Queen Anne Boulevard needs a front setback of 20 feet, or the
average of the neighbors if that is less. Zonara would accept 15 or 10 feet there. It is not in the list of special
cases, because a test ties that list to the locked applications.

**The start date** was taken from an architect's guide. A city document now confirms 21 January 2026
([page 1](https://www.seattle.gov/documents/Departments/OPCD/SeattlePlan/StateZoning%20ComplianceCleanUpSEPADRAFTOrdinance.pdf)).

## Later ordinances

The City Clerk keeps each ordinance as a PDF. We searched the text of numbers 127377 to 127571 for `23.44.` and
`23.42.022`, where all ten rules are. No later ordinance has either one. The last was passed on 1 December 2026.

- **127531 is not in the archive.** The ones around it were passed on 20 and 26 October 2026.
- 127379 is a scan. Its first page says that it is about the Ethics Code.
- Ordinances passed after 1 December may not be in the archive yet.
- Some later ordinances change definitions in Chapter 23.84A. Those we found are about data centers, detention
  centers and vehicle storage.

## The online code

The city's code is on [Municode](https://library.municode.com/wa/seattle/codes/municipal_code). That website
refuses automated visitors, so a person has to open it. A
[copy by another company](https://www.zoneomics.com/code/seattle-WA/chapter_7) names only Ordinance 127376 in the
history of sections 23.44.050 to 23.44.100. That agrees with the search, but it is not an official source.

To confirm a rule, open its section there, compare each number in the table above, and look at the history line
at the end of the section. It should name Ordinance 127376 and nothing later. Then set
`checked_against_code: true` for that rule.

## A change that may come

In October 2026 the city published a
[draft to clean up these rules](https://www.seattle.gov/documents/Departments/OPCD/SeattlePlan/StateZoning%20ComplianceCleanUpSEPADRAFTOrdinance.pdf).
We found no sign that it has been passed. It keeps the ten limits, but it would add two choices that Zonara does
not have:

- a front setback equal to the average of the two neighbors, on a lot that is not on a corner
- a home closer to the side lot line, if the neighbor records an easement

When it passes, check the rules again.
