How do we actually make this?
- We will be using a 1.5km radius around Yonge-Eglinton as the bases for experimentation
- For a visual demo, we will be comparing information on a per building basis. 
	- The baseline would be buildings that have a recent public record of some kind. This includes: rental registry, condo registry, housing and building permits. The city also list schools, places of worship, and many public service buildings like libraries, police stations etc. Information within the past 20 years will be considered
	- The AI alternative, will use these techniques for estimates: footprint and height of a building from the City's 3D map, full list of addresses and locations, businesses from OpenStreetMap and city licenses. Together, for residentials, this aims to figure estimate the number of floors and homes in a building, and for businesses, estimate what type of business, amount of customers. For offices, number of employees, etc.
- For a more stats driven demo over an entire area. the methodology for the AI alternative doesn't change, but instead, we will compare it against broader data that should be more accurate, but less specific.
	- Four comparisons, each against a full count of the area:
		- Homes: census, 66 small areas inside the circle
		- People: census, same areas
		- Jobs, total and by type (offices, shops and services, institutions): [City job survey](https://open.toronto.ca/dataset/toronto-employment-survey-summary-tables/), 2025, for the Yonge-Eglinton plan area. One total for the whole area, not split into smaller ones
		- Type of home (house, low-rise apartment, 5 or more storeys): census, same areas
	- 2026 version (December 2026 buildings)
		- Jobs: 28,840 against 31,950 (2025), 10% low. Offices 16,200 against 20,500, shops and services 8,800 against 8,200, institutions 3,400 against 3,100
		- Homes and people: wait for the 2026 census. The AI says 49,606 homes and 76,927 people in the same 66 areas; the 2021 census is too old to grade that
	- 2021 version (2021 building shapes, saved in `archive/2021`), the fair test against the 2021 census
		- Homes: 42,303 against 40,451 (2021), 5% high
		- People: 77,170 against 67,752 (2021), 14% high
		- Jobs: 34,354 against 31,950 (2025), 8% high
		- Homes in buildings of 5 or more storeys: 76% against 68% (2021), too many
		- About 7% of the plan area's floor space is outside the circle and has no AI estimate, so the real jobs gap is probably a bit bigger
		- The AI gives total jobs per building; the split by type is worked out from its shares of floor space
		- Type of home: the census counts lived-in homes, the AI counts all homes
	- Compare each source with its own year. The 2026 census population and home counts come out on February 10, 2027; small areas that day not confirmed
	- Not compared: age, income and other facts about residents, which the AI does not estimate. No source found for number of customers

Test subjects?
- Baseline: concrete facts already on record about each building. No estimates; a building with no record stays "unknown"
	- Already use (built for the whole circle, 8,466 buildings, in `baseline/known.csv`, each fact with its source)
		- Homes: City rental registry, condo registry (2006 to 2018), community housing, permits for finished new buildings
		- Homes in houses: the house type on a building permit, such as detached = 1. A basement apartment would be missed
		- Use: building permits, and City lists of schools, places of worship, libraries, police and fire stations, child care centres, and City-owned buildings
		- Cutoff: permits and condo registrations from 2006 on, about 20 years (Ray, temporary). Permits now run to December 2026. Each fact carries its year; City lists count as current
	- Could add
		- [City zoning map](https://open.toronto.ca/dataset/zoning-by-law/): shows what is allowed, not what is there
		- Property assessment records (MPAC): the best source, but not open
	- Not on record for single buildings anywhere found: people and jobs. For those there are only area totals, from the census and the City
- AI alternative: AI judges each building from its clues
	- Already use
		- Claude, one row of clues per building. Gives floor space by use, homes, people, jobs, confidence and a reason
		- Shapes and heights: City 3D Massing from 2025, plus new buildings from the December 2026 model. The 2026 model gives most buildings one height, usually the roof peak, so it is not used for older ones
		- Whether a new-building permit is still open and its date, so it can spot unfinished towers. It does not see the permit's use or number of homes
		- Addresses, property lots, business licences: City open data
		- Businesses: OpenStreetMap
	- Could add
		- Street photos: [Mapillary](https://www.mapillary.com/developer/api-documentation). Tried on 324 buildings, just missed the pass mark (below). Only about 21% of buildings have a clear photo. Showing one needs the Mapillary logo, a credit and a link; the terms I could read don't mention AI analysis. Google's [map tile rules](https://developers.google.com/maps/documentation/tile/policies) bar image analysis, so avoid Google Street View unless its own terms allow it
		- Aerial photos: to see roofs, parking and entrances; source still to pick
		- More businesses: [Overture Places](https://docs.overturemaps.org/guides/places), free, with a score for how likely each place exists. Tried on 613 buildings, missed the pass mark (below)
		- Zoning map, as an extra clue
		- Web search per building, for unit counts and tenants. Must block the records we grade against
		- Several AI runs per building: average them, and use disagreement as a confidence check
- Keep it fair
	- Both cover the same area and the same cleaned buildings. Try AI extras one at a time to see what each adds
	- The baseline facts are also the answer key: the AI is graded on the buildings where a fact exists, and adds something new where none does
	- People and jobs can only be graded by area
	- Simple formulas are an extra check that the AI is worth using: floor area / 90 m² = homes, and census totals spread over buildings by floor area (in `census/`)
	- The AI never sees any recorded use or home count, census counts or City job counts. It does see business licences, so those stay out of the baseline
	- The AI has now estimated all 8,466 buildings, with fresh runs that saw no records (see [[Demo]])

How much does the baseline know?

| In the circle | Known | Out of |
|---|---|---|
| Main use | 3,483 buildings (41%) | 8,466 |
| Main use, large buildings (over 1,500 m² of floor) | 363 (86%) | 421 |
| Share of all floor space with a known use | 76% | |
| Homes, counted in a registry or permit | 195 buildings, about 28,700 homes | |
| Homes, from a house permit | 2,283 houses | |
| People, jobs, split between uses | 0 | 8,466 |

- 4,983 buildings have nothing on record, mostly houses
- Where two sources count homes in the same building, 13 of 18 pairs match exactly. The rest differ, sometimes a lot, so "known" is not always right. The demo shows every count
- A school or church in a list may only rent a room, so it counts as one vote beside the permits
- Permits can be wrong or old. House permits on large buildings were thrown out (14), as were counts that clearly cover only part of a building (3)
- In 8 places the record and the 3D shape describe different buildings, such as a new tower still listed as the old one. These are left out when grading homes

How does the AI compare with simple formulas? (2021 version)

| Average miss, whole circle | Homes per small area | People per small area | Homes per building |
|---|---|---|---|
| AI | 16% | 20% | 19% |
| Census totals spread by floor area | 23% | 22% | 50% |
| Floor area / 90 m² | 48% | not tried | 20% (was 31%, see below) |

66 small census areas, and 180 buildings with a counted number of homes (typical miss).

- Corrected in 0.0.2: the formula used to get one home for every building under 13 m, which made it look worse than it is. With floor area / 90 m² everywhere it misses by 20% here, close to the AI's 19%. The 48% still uses the old rule
- The AI is ahead on all three, but only slightly on people and on homes per building. In Davisville alone, earlier, it only tied with the census formula on homes and people
- The census formula starts from correct totals, so its overall total is closer (1% off, against 5% for homes and 14% for people). The AI never saw them
- Only the AI gives use, jobs, confidence and a reason
- In the 2026 version the AI's typical miss is 17% on homes per building, against 20% for floor area / 90 m² (30% against 32% at Spadina and Bloor). A lead this small could be luck

Do extra clues help the AI? (December 2026)

Each was tried with two fresh sets of AI runs on the same buildings, one with the extra clue and one without. The pass mark was written first. The table uses the labels of that time. With the new labels both still miss: photos 87.7% to 89.2% (13 fixed, 12 broken), Overture 87.0% to 87.1%.

| | Without | With | Pass mark |
|---|---|---|---|
| **Street photos**, 324 buildings | | | **Missed** |
| Main use, average of four types | 83.5% | 88.3% | up 3 points: met |
| Buildings fixed / broken | | 18 / 13 | twice as many fixed: missed |
| Homes per building, typical miss (72 buildings) | 31% | 23% | not deciding |
| **Overture listings**, 613 buildings | | | **Missed** |
| Jobs in the plan area, against 31,950 | 15% low | 1% high | within 10%: met |
| Offices / shops / institutions | 25% low / 0% / 4% high | 12% low / 21% high / 21% high | two of three closer: missed, only offices |
| Main use, average of four types (404 buildings) | 86.3% | 86.6% | no drop over 1 point: met |

- Photos fixed 14 and broke 2 where the AI called the photo useful, and fixed 4 and broke 11 where it was only some use. With the new labels that is 10 and 4 for the useful ones. Seen after grading, so it needs a fresh test
- Overture's near-perfect jobs total is partly luck: offices still too low, shops and institutions too high. It clearly helps where we had no business listed, such as the office buildings at 30 Soudan and 88 Eglinton W
- The same clues gave 28,840 jobs in the main run and 27,196 in this one, so about 6% of any total is just the AI varying
- Not perfectly blind: the runs could see Ray's recent chat messages. Those held no records or scores, but one quoted an earlier AI reason about 70 Roehampton. Both sides of each trial saw it. The main 2026 run was before that message
- Some records look wrong: 931 to 939 Avenue Rd are recorded as houses, but their permits also say apartment building. Scores were not changed

Does it work somewhere else? Spadina and Bloor (December 2026)

Same 1.5 km circle, same code and same instructions to the AI, nothing tuned. 6,661 buildings. Everything is in `areas/spadina-bloor`; its location settings are in `area.json` there, and Yonge-Eglinton's are in the main folder.

| | Yonge-Eglinton | Spadina and Bloor | Pass mark |
|---|---|---|---|
| Jobs, against the City's 2025 survey | 10% low | 12% high (25,748 against 22,890, University of Toronto area) | within 10%: missed |
| Homes, total where counted | 9% low | 10.2% low (13,668 against 15,221, 163 buildings). Was 9.3% before the count rule below | within 10%: just missed |
| Homes per building, typical miss | 17% | 30% | not deciding |
| Main use, average of four types | 80% (83% before the record rules changed) | 74% (69% with the old labels) | at most 5 points lower: missed |
| Main use, plain share right | 97% | 89% (79% with the old labels) | not deciding |

- Only 24% of the AI's 108,671 jobs here are inside that plan area. The rest, such as the hospitals and Bay Street offices, has no recent count
- Looked for more City job counts (December 26, 2026). The 2025 survey is only open for plan areas, and no other plan area is inside the circle. The Downtown Plan is only 29% inside. The last open counts by neighbourhood are from 2011
- Rough check with 2011 counts, raised 23% for citywide growth (`ai/fetch_jobs.py`, rule in `ai/Rules.md`). Not a test:

| Neighbourhood | AI | 2011 count | Raised to 2025 |
|---|---|---|---|
| Annex | 24,905 | 25,719 | 31,701 |
| University | 23,688 | 10,967 | 13,518 |
| Yonge-Eglinton | 12,308 | 11,746 | 14,478 |
| Mount Pleasant West | 12,534 | 13,311 | 16,407 |

- The University row shows how weak this is: the City's own 2025 count for the smaller campus plan area is 22,890, so the 2011 count is not comparable there
- The AI has 92% to 94% of homes lived in for a typical large building. In areas of mostly large buildings the 2021 census had 80% to 86%, during COVID. Check again with the 2026 census
- It recognised the university: 20,546 institution jobs against 17,960. Offices are too high (4,571 against 2,360) and shops, services and community too low (616 against 2,520)
- The old labels were unfair to joined houses: more than 4 homes in a joined row counted as an apartment building. Fixed after grading, see the rules below
- The record rules changed after this test, see below. That moved Yonge-Eglinton from 83% to 80%, so the gap is now 6 points. Still a miss
- 105 recorded apartment buildings are still labelled business or mixed. For most of them the only record is a permit that says apartments, and most have a business listed, so some records may just leave out the shops
- Small apartment buildings (under 12 m) are the real weak spot in both areas: the AI finds 72% of the homes at Yonge-Eglinton and 52% here. The registry mostly lists buildings with 10 or more homes, which explains part of it
- Background: 42,385 homes and 74,922 people against 34,692 and 55,655 in the 2021 census. Too old to grade, but the people number looks high; check it against the 2026 census

AI setup 0.0.2 (December 30, 2026)

Same AI answers, better labels and checks. Exact rules, written before rescoring, are in `ai/Setup-0.0.2.md`. Ray approved the five changes after a test on 2,203 other buildings.

| | Yonge-Eglinton 0.0.1 | 0.0.2 | Spadina and Bloor 0.0.1 | 0.0.2 |
|---|---|---|---|---|
| Main use, average of four types | 79.8% | 80.6% | 74.1% | 78.5% |
| Same, without renaming records | 79.8% | 79.8% | 74.1% | 74.1% |
| Range holds the counted homes (aim: 80%) | 66% | 83% | 65% | 81% |
| Homes total, where counted | 9% low | same | 10.2% low | same |
| Same, without doubtful counts | | 8.4% low (5 left out) | | 8.3% low (10 left out) |
| Floor area / 90 m², typical miss | 31% (unfair) | 20% | 50% (unfair) | 32% |

- Almost all of the gain in main use comes from renaming records (8 and 84), not from the AI. The pass marks for Spadina and Bloor were set before that, so it stays a miss
- The new workplace label touches only 1 and 9 buildings here. It matters in areas with industry
- Still too low: homes, and office jobs. Not touched by 0.0.2
- The tables above and the trials use 0.0.1 labels

Our own rules

The AI gives shares of floor space, homes, people and jobs. These rules are ours, not the AI's and not the City's. Unless a name is given, Claude chose them.

- What is one building
	- Shapes that touch on the same property lot, or mostly overlap, are joined. Shapes under 45 m² are dropped
	- One storey is 3 m
	- If the City's 2026 file says a building got much taller but its 3D model does not show it, the 2025 shape stays
- Labels made from the AI's numbers (`ai/labels.py`)
	- House: up to 4 homes per address. Above 15 m or 1,500 m² of floor, up to 4 homes in all. Otherwise apartments. Was 4 homes per joined building
	- Mixed: at least 20% homes and at least 20% shops, offices or institutions, about one floor in five. Was 5% and 10%. Anywhere from 10% to 33% moves the average by only 1 to 2 points; 20% was picked for its meaning and is not the best score in either area
	- Anything else goes by its largest use. If that is "other" and there are 5 jobs or more, it is a workplace and counts as business (0.0.2)
	- When grading, business and mixed count as one group
	- Unfinished: 5 or more homes and nobody living there
- Reading the records
	- Nothing older than 2006 (Ray, temporary)
	- Houses split into flats, duplexes and triplexes are houses. "Multiple unit" buildings are apartments
	- Full list in `baseline/Rules.md`. Rewritten December 26, 2026, before scoring again
	- Only issued permits count. Demolitions, signs and tents do not. Once a new building is finished, older permits at that address stop counting
	- If the permit's type is vague, its written use decides
	- One vote per project, not per permit. Projects from 2017 on decide, older ones only if there is nothing newer. Ties go to the newest
	- Mixed needs at least 20% of projects for homes and 20% for business
	- Student residences, shelters and care homes are institutions. Rooming houses are houses. Hotels are business
	- A school or church in a list counts as one vote. The child care list only decides if nothing else does
	- Effect: 137 of 8,466 buildings changed at Yonge-Eglinton and 212 of 6,661 at Spadina and Bloor. The AI's answers did not change. The average fell at Yonge-Eglinton mostly because of nine new hard institutions, such as group homes and a daycare in a house
	- The photo and Overture trials were graded on the earlier records
	- Low apartment records (under 12 m) are renamed to match the AI's labels: community housing with up to 4 homes per address is a house, and a permit's apartments with a business there are mixed (0.0.2)
	- Counts under 45 m² of floor per home are flagged as maybe covering another building. They still count in the main totals (0.0.2)
	- House permits are ignored above 15 m or 1,500 m² of floor
	- When home counts differ, the largest that leaves at least 30 m² of floor per home is used. Before, the rental registry always won. This changed 1 count at Yonge-Eglinton and 6 at Spadina and Bloor
	- Counts over 200 m² per home in buildings over 1,500 m² are flagged as maybe covering only part of the building
	- Home counts are ignored above 400 m² per home, and not graded below 30 m² per home or when a newer permit has over 1.2 times the homes
- Simple house-sized buildings: under 450 m² and 13 m, no business, at most 3 addresses
	- The AI picks one use, and one of nine reasons. We wrote the reasons
	- "Shop with homes above" is set to 60% homes and 40% shops
- Pass marks: 10% on area totals is Ray's. The rest are Claude's
