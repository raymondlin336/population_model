# AI setup 0.0.2
Rules written December 30, 2026, before rescoring the two neighbourhoods. Ray approved the five changes. They were tested in 56 extra AI runs on 2,203 other buildings (local branch `claude/th5-bigger-area-50b740`, `research/TH5/next`).

**No new AI runs.** The answers in `ai/answers` are the ones from 0.0.1 and are not edited. 0.0.2 changes how we read and check them. 0.0.1 is kept as the git tag `ai-0.0.1`, with its scores in `results-0.0.1.json`.

| | Change | Exact rule | What it changes |
|---|---|---|---|
| 1 | Workplaces that were "other" | If the largest share is "other" and the AI gives 5 jobs or more, the type is industrial or other workplace, and counts as business | Our label |
| 2 | Wider ranges for homes | Each side of the AI's range is stretched 1.65 times away from its estimate and rounded to whole homes. Never below 0, or below 1 if the AI's own low end was at least 1 | The range shown |
| 3 | Doubtful home counts | A counted building with under 45 m² of floor per home is flagged: the record may cover another building too. Totals are shown with and without them; the main figure keeps them | The check |
| 4 | Same names for low buildings | Only for records that say apartment, under 12 m. Community housing with up to 4 homes per address is a house. If the record is a building permit and a business is mapped or licensed there, it is mixed | The record's label |
| 5 | Fairer simple formula | Floor area / 90 m² for every building. Before, we gave every building under 13 m one home, which made the formula look worse than it is | The comparison |

## Read before trusting the scores
- Change 4 raises scores without the AI getting better, so old and new are shown side by side. It also uses mapped businesses and licences, which the AI saw too, so for those buildings the record is no longer fully independent
- The 1.65 was learned from 0.0.1 results that include these two neighbourhoods. The fairer check is the new places in the 56-run test: 81% and 77%
- 1.65 stretches houses too, but most have a range of one number, which stays the same

## Seen before writing this
Changes 1 and 2 had already been tried on both neighbourhoods: 1 changes 1 and 9 buildings, and 2 gives 82% and 78%. For change 5, the formula's typical miss was known: 20% and 32%. Changes 3 and 4 had not been counted here.

## Results
Added after scoring. 0.0.1's scores were reproduced exactly first, so every difference comes from the five rules.

| | Yonge-Eglinton 0.0.1 | 0.0.2 | Spadina-Bloor 0.0.1 | 0.0.2 |
|---|---|---|---|---|
| Main use, average of four types | 79.8% | 80.6% | 74.1% | 78.5% |
| Same, without change 4 | 79.8% | 79.8% | 74.1% | 74.1% |
| Range holds the counted homes | 66% | 83% | 65% | 81% |
| Homes total, where counted | 9% low | same | 10.2% low | same |
| Homes total without flagged counts | | 8.4% low | | 8.3% low |
| Floor area / 90 m², typical miss | 31% | 20% | 50% | 32% |

- Workplaces relabelled: 1 and 9. Records renamed: 8 and 84. Counts flagged: 5 of 187 and 10 of 163
- Rounding ranges to whole homes adds about 3 points at Spadina-Bloor (78% without it) and almost nothing at Yonge-Eglinton
- When a townhouse record became a house, the demo's source badges for it were worked out again, so house permits now back it up
