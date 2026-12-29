# Where the lot shapes come from

"Find your lot" uses the public map services of the City of Seattle and King County. Nothing is copied from a
city website, and no paid service, account or key is involved. Everything below was checked on 28 and 29
December 2026.

## The map layers

| Layer | What Zonara uses it for | Updated | Source line | City catalog |
| --- | --- | --- | --- | --- |
| Master Address File, `TRANSPO_MAFDAP_PV/FeatureServer/0` | The list of addresses, and the place of each one | Daily | City of Seattle, Enterprise Data | [ctqe-m6xd](https://cos-data.seattle.gov/d/ctqe-m6xd) |
| Parcels, `PARCEL_GEO/FeatureServer/0` | The outline, parcel number, recorded area and neighbors | Every three months | City of Seattle, Office of Planning and Community Development | [gukm-4mcu](https://cos-data.seattle.gov/d/gukm-4mcu) |
| Development Sites, `Development_Sites/FeatureServer/0` | Only to see if the building department draws the same outline | Daily | City of Seattle | [g337-jqnv](https://cos-data.seattle.gov/d/g337-jqnv) |
| City of Seattle, `City_of_Seattle/FeatureServer/0` | Only to see if an address without a lot is outside the city limits | Last edited 22 September 2026 | City of Seattle | |
| King County Parcels, `PARCEL_AREA_439/FeatureServer/0` | Only to see if the county now draws the lot differently | Last edited 26 December 2026 | King County GIS | |

The first four are under `https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services`, and the county's
is under `https://services.arcgis.com/Ej0PsM5Aw677QF1W/arcgis/rest/services`. Open a layer's address in a
browser to see its fields.

**Terms.** The city's [open data policy](https://www.seattle.gov/documents/Departments/Tech/OpenData/COS_OpenDataPolicy.pdf)
lets anyone use the data on its portal without registering, and may ask for the source to be named. The city
gives no warranty about accuracy or property boundaries. Parcels start with King County, whose
[terms](https://www.kingcounty.gov/About/dataTermsOfUse.aspx) ask for the words "Data provided by permission
of King County". The page shows both sources under every map. Rishit approved the use of this service on
28 December 2026.

**What is left out.** The parcel layer also has assessed values and property names. Zonara does not ask for them.

## From an address to a lot

```mermaid
flowchart TD
  U[User types an address] --> A[POST /addresses]
  A -->|house number and one word of the street| M[(City address list)]
  M --> L[List of matches<br>marked as same or similar]
  L -->|the user picks one| B[POST /lot]
  B -->|address ID| M2[(City address list)]
  M2 -->|point on the map| P[(City parcels<br>that contain the point)]
  P -->|none| O[(City limits)]
  O -->|outside| X[Message: outside Seattle]
  O -->|inside| N[Message: no lot here]
  P -->|more than one| C[The user picks a lot] --> B
  P -->|one parcel number| S[(All pieces of that parcel)]
  S --> J[Check and join the pieces]
  J --> D[Map, areas, sources and caution]
  E[(Neighbors and building<br>department outline)] -.->|optional| D
  K[(King County's<br>current parcels)] -.->|warning if it differs| D
```

The two layers share no key: an address has no parcel number. So Zonara asks which parcel contains the
address point. That is a match by place, and these are its limits:

- In a random sample of 250 Seattle addresses, 247 points were in exactly one lot and 3 were in two. For two
  lots the user picks. Zonara never picks one, and never takes the nearest lot when there is none.
- A point can sit on the wrong lot if the city placed it wrongly. The page shows the county's own address for
  the lot, so the user can compare. It is often a different number on the same lot.
- Roads and water have a code instead of a ten-digit parcel number. Zonara says that there is no lot.
- The address list also has places outside Seattle whose mail says Seattle, such as White Center. The parcels
  stop at the city limits, so these have no lot. Zonara then looks at the city limits and says that the address
  is outside. In a random sample of 700 addresses, 36 were outside and all 36 had no lot. If the city limits
  cannot be reached, the message only says that this is one of the possible reasons.
- The city cuts one lot into pieces where zones and other layers cross it. Zonara joins the pieces when their
  edges are within 0.01 feet, and keeps separate parts and holes as they are.
- The outline can be damaged in the city's data. Zonara then shows no map, because a repair would invent a
  boundary. In a sample of 12,000 pieces there were none. The main University of Washington campus has one.
- The building department sometimes draws another outline for the same site. The page says so when less than
  98% of the two outlines overlap. That was the case for 6 of 24 library buildings.

## When the city's copy is out of date

The city copies its parcels from King County every three months. A lot that was split since then still has its
old outline there, so Zonara also asks for the county's current outline of the same parcel number. The page
warns above the map when an edge is more than 2 feet away, or when the county no longer has that number. The
drawing itself stays the city's.

In a random sample of 2,461 Seattle parcels on 29 December 2026:

| | Parcels |
| --- | --- |
| Warning | 31 (1.3%) |
| Of these, parks, water, roads, airports, a marine terminal and industrial land | 19 |
| Edges between 1 and 2 feet away, no warning | 7 |

- **Why 2 feet?** The two maps draw an unchanged lot a little differently, mostly by less than 1 foot.
- **Why not the share that overlaps?** Half a foot on a narrow townhouse lot already changes that share by 4%,
  and a small piece cut from a large lot hardly changes it.
- The warning says that the outline may be out of date. It cannot say why, and a redrawn edge looks the same as
  a split.
- If the county cannot be reached, the lot is still shown, with a line that says it was not compared.
- The county can be late too. No warning does not prove that the outline is current.

## What the outline can include

An outline can include land under a public street or under water. The page does not point this out yet, so the
outline alone must not be used for setbacks or for the size of a yard.

**This is a tax lot.** It is not a survey or a legal boundary, and it is not the area where someone may build.
This page does not check any zoning rule.

## The map grid

The service stores everything in EPSG:2926: NAD83(HARN) / Washington North, in US survey feet
([definition](https://epsg.io/2926)). Zonara keeps that grid for the drawing and the areas, so lengths need no
conversion. Its north is about one degree away from true north in Seattle.

Only the latitude and longitude of the address need a conversion. `to_degrees` in `zonara/lots.py` does it, and
a test compares it with four of the service's own answers. They agree to eight decimal places, which is about
a millimeter. The service also accepts `outSR`, and an answer in another grid is refused.

## When the service is slow or down

| | Value |
| --- | --- |
| Longest wait for one try | 5 seconds without any data |
| Tries | 2, half a second apart. Only after a timeout, a lost connection, or the codes 429 and 5xx |
| Largest reply | 5 MB |
| Rows in one reply | The service stops at 2,000. An answer that was cut short counts as an error |
| Saved answers | 1 hour, at most 500, in the memory of one copy of the API |

- The service reports errors with the status 200, so Zonara also looks inside the reply.
- An error is never saved, and neither is "no lot here". The next try asks again.
- There is no way to clear one saved answer. It ends after an hour or when the API restarts. An hour is short
  beside daily and three-monthly updates.
- On Vercel each copy of the API has its own memory, so a question can reach the city more than once.
- If only the neighbors, the building department's outline or the county's outline fail, the lot is still shown.
- The user reads a short message. The log gets the kind of error, and never the address or the lot.

**Rate limit.** The city publishes no limit that we found. A reply names 28,800 units a minute for the whole city
service, and one simple question used 2. A lot needs six questions, and one of them goes to the county. Zonara's own limit is 300 requests a
minute from one visitor in one copy of the API.

## The library

Joining outlines with holes is easy to get wrong, so the API uses [Shapely](https://shapely.readthedocs.io)
(BSD license). It brings NumPy with it. The map itself is plain SVG, without a map library or background tiles,
so no other company learns which address someone looked at.

## Check the live service by hand

The automated tests use saved replies and never call the city. To check the real service:

    python scripts/check_city_service.py

It looks up four public buildings and compares them with `tests/city/expected.json`. It also looks up a
library just outside the city limits. To check the page itself,
start the web demo, open http://localhost:3000/lots and search for the buildings in the table below. Look up the
same parcel number in [King County Parcel Viewer](https://gismaps.kingcounty.gov/parcelviewer2/) and compare the
shapes. Then turn off your internet connection and search for another address: a clear message should appear.

### Ten public addresses

These are public library buildings, with the addresses that
[the Seattle Public Library](https://www.spl.org/hours-and-locations) publishes. Nobody lives there. Each one
found a lot on 28 December 2026. Whether the shape matches the city's map is for a person to confirm.

| Library | Address | Why it is useful |
| --- | --- | --- |
| Central | 1000 Fourth Ave. | The map and the county's records disagree about the area |
| Ballard | 5614 22nd Ave. N.W. | The city stores the lot in two pieces |
| Columbia | 4721 Rainier Ave. S. | Irregular outline |
| Douglass-Truth | 2300 E. Yesler Way | Many corners, and another building department outline |
| Fremont | 731 N. 35th St. | Irregular outline |
| Green Lake | 7364 E. Green Lake Dr. N. | The county names another street |
| International District | 713 Eighth Ave. S. | The county lists another house number |
| Lake City | 12501 28th Ave. N.E. | Another building department outline |
| Northgate | 10548 Fifth Ave. N.E. | Large lot that the library shares |
| Rainier Beach | 9125 Rainier Ave. S. | Large irregular lot |

### Ten homes

Libraries are not ordinary lots, so ten homes were picked from a random sample of 250 home lots, spread over the
city and over these types. **The addresses are not here, because people live there.** The computer compared each
one with King County's own parcel layer on 28 December 2026. "Difference" compares the measured area with
the recorded one.

| Type | Same parcel number | Outlines overlap | Difference | Building department's outline |
| --- | --- | --- | --- | --- |
| Interior lot | Yes | 100% | under 1% | Differs |
| Corner lot | Yes | 100% | under 1% | Same |
| Alley behind the lot | Yes | 100% | under 1% | Same |
| Corner lot with an alley | Yes | 99.8% | under 1% | Same |
| Streets at both ends | Yes | 100% | 4% | Differs |
| Irregular outline | Yes | 99.8% | 7% | Same |
| Stored in several pieces | Yes | 99.8% | under 1% | Same |
| Duplex | Yes | 99.7% | under 1% | Same |
| Townhouse on a small lot | Yes | 100% | under 1% | Differs |
| Chosen because the areas differ | Yes | 100% | 8% | Same |

**A person has not checked these yet.** The lot types also come from a calculation on the map. And the city's
parcels start with King County, so this shows that Zonara finds the right lot, and not that the county's
outline matches the ground.

**Why two areas?** One is measured on the outline. The other is a number in the county's records. In a random
sample of 789 parcels the usual difference was 0.2%, and 5.2% of them differed by 5% or more. The data does not
say why, so the page shows both.
