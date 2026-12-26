# The demo

A clickable 3D map of the 1.5 km around Yonge and Eglinton, Toronto, as of December 2026, with 8,466 buildings. It shows what public records know about each building beside what an AI estimated without seeing the recorded uses or home counts. Part of [[Idea]]; method in [[Development]].

**Open it:** `demo/index.html` in this folder, or the private page on claude.ai.

**Second neighbourhood:** Spadina and Bloor has its own demo, `areas/spadina-bloor/demo/index.html`, with 6,661 buildings. It is the same page with its own data. Its results are in [[Development]]. The numbers below are for Yonge and Eglinton.

- **Side by side:** records on the left, AI on the right
- **Combined:** strong colours are on record, pale colours are the AI filling the gaps
- Click a building for its uses, homes, people, jobs, how sure each side is, the reason, and Sources checked: which of our 11 record sources mention it, what they say, and which one set the main use

## How accurate it is
| | AI | Real | Gap |
|---|---|---|---|
| Jobs, Yonge-Eglinton plan area | 28,840 | 31,950 (2025) | 10% low |
| Homes, 187 buildings with a count | 22,898 | 25,148 | 9% low |

- About 7% of the plan area's floor space is outside the circle, so part of the jobs gap is just missing buildings. Offices are the weak spot: 21% low
- Homes and people for whole areas cannot be graded until the 2026 census (counts start February 10, 2027). The 2021 version was 5% high on homes and 14% high on people
- Main use: matches the record in 97% of 3,483 buildings. Most are houses, which are easy. Apartments 81%, business or mixed 76%, institutions 62%
- Homes in one building: typically 17% off, and too low in 141 of 187
- Its likely range held the counted number in 123 of 187 (66%). It was meant to be 80%, so the ranges are too narrow
- People and jobs cannot be checked for one building, and each building says so. Shared living, such as student rooms and care beds, is explained where it shows up. If the AI calls a building unfinished but a record suggests it is in use, that is shown too
- The City's job count covers 99% of the AI's jobs in this circle
- Homes in houses are assumed from the permit's house type, not counted. They are shown that way and are not in these scores
- Two new towers were left out of the homes check because their records describe other buildings. With them in: 189 buildings, 4% low in total, still 17% off in a typical building
- Badges in the records column are the public records searched. Lit ones back the answer, dashed ones say otherwise, grey ones have nothing usable
- How sure: for records, whether other sources back them up. For the AI, how often it was right when it gave the same answer with the same rating. Rules in `baseline/Rules.md`
- Confidence means something: over 99% right when high, 91% when medium, 71% when low. But most of those are houses. At Spadina and Bloor, medium was right for 96% of houses and only 58% of apartments
- For 6,584 simple house-sized buildings the reason is one of nine sentences we wrote; the AI only picks which one. The demo says so
- The type of building is our label, made from the AI's numbers. The rules are in [[Development]]
- It calls 12 buildings unfinished (4,383 homes, nobody living there yet). At least one is wrong: 105 Eglinton Ave E has been a condo since 2017. Part of 65 Broadway is also already rented
- Shares of floor space, and people and jobs in single buildings, cannot be checked with the open data found

The first version covered Davisville only (940 buildings). It is still in the GeneralPlanning vault, under `Claude/living-neighbourhood`.

## Rebuild it
Run from the project folder with `.venv`: `shapes/fetch.py`, `shapes/merge.py`, `shapes/buildings.py`, `baseline/match.py`, `ai/score.py`, `demo/export.py`. For Spadina and Bloor, run the same scripts from `areas/spadina-bloor`; its place names and settings are in `area.json`. Its page is copied from `demo/index.html`, so change that one. The 2021 version is in `archive/2021`. The AI's instructions are in `ai/Brief.md`, the grading rules in `ai/Rules.md`, and its answers in `ai/answers`.
