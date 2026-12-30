# AI estimates for December 2026: rules
Written before any estimate existed. The 2021 version, with its own rules and results, is in `archive/2021`.

**Who gets estimated:** all 8,466 buildings in the circle, all fresh, all with the same clues. Separate Claude runs, each given only its own sheet.

**The AI sees:** footprint and height of each part, lots covered, touching buildings, addresses, place names, mapped businesses (OpenStreetMap, December 2026), current business licences, whether the shape comes from the 2015 scan or from plans, and whether a new-building permit is still open and its issue date.
**It does not see:** any other permit detail (type, homes, use), any other baseline fact, census counts, city job counts, earlier estimates, or how earlier estimates scored.

**New since 2021:** the AI is told that some homes and work space are empty, that some towers are unfinished, and what each use means.

**Per building, against records up to December 2026**
1. Main use in four groups (house, apartment, business or mixed, institution): share right, and the average of the four groups.
2. Homes where a number is on record (registries, new-building permits), leaving out places where the shape does not fit the record: typical (median) miss, share within 25%, how many too low.
3. Confidence: high should be right more often than medium, and medium more than low.

**Per area**
4. Jobs in the Yonge-Eglinton plan area against the City's 2025 survey (31,950). About 7% of its floor space is outside the circle.
5. Homes and people cannot be graded fairly until the 2026 census counts (February 10, 2027). They are shown beside 2021 counts only as background. The 2021 version remains the fair test of area totals.

**Good enough** (Ray): area totals within 10%. All results are reported, better or worse.

## Changed after grading
- Two new towers (65 and 73 Broadway) were graded against rental registry entries that do not describe them: one covers only one of two towers, the other is the 1963 building that stood there before. A general rule in `baseline/match.py` now leaves out any new shape whose newer building permit has over 1.2 times the listed homes. The AI's answers were not touched. Both scores are reported.
- Labels: a house is now up to 4 homes per address (was per joined building), and mixed now needs at least 20% homes and at least 20% work space (was 5% and 10%). See `ai/labels.py`. The AI's answers were not touched. Main use: 97% right before and after; average of four groups 83.1% before, 83.2% after. Old scores are in `results-old-labels.json`.
- Records: the rules in `baseline/Rules.md` replaced the first ones. Main use at Yonge-Eglinton: 97% right before and after; average of four groups 83.2% before, 79.8% after. Spadina and Bloor: 88.7% before and after; 74.2% before, 74.1% after. Old scores are in `ai/results-old-records.json`.

## Rough job check with older counts
Written December 26, 2026, before comparing.

- The City publishes 2025 jobs only for plan areas. Its last open counts by neighbourhood are from 2011
- Used: neighbourhoods at least 95% inside the circle. University and Annex at Spadina and Bloor; Yonge-Eglinton and Mount Pleasant West at Yonge and Eglinton
- The 2011 count is raised by the growth in all jobs in the city, 1,317,309 to 1,623,710, or 23%. Real growth was not even
- A building belongs to the neighbourhood its middle is in. The 4% of Annex outside the circle has no AI estimate
- Background only. No pass mark, because the counts are 14 years older. The 2025 plan areas stay the real test
- The areas overlap with the plan areas, so the two checks are not independent and must not be added up

## Setup 0.0.2
Labels, ranges and checks changed on December 30, 2026, with the same AI answers. Rules and results are in `Setup-0.0.2.md`. Scores from before are in `results-0.0.1.json`.
