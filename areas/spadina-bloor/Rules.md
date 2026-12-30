# Does it work in a second neighbourhood? Rules
Written before any estimate existed. Ray picked Spadina and Bloor.

**Area:** 1.5 km around Spadina and Bloor, the same size as Yonge-Eglinton (Ray). It covers all of the University of Toronto plan area, which has its own job count from the City.

**Nothing is tuned for this area.** Same code, same clues, same instructions to the AI as the December 2026 run at Yonge-Eglinton; only the place name changes. No photos, no Overture listings.

**Every building is estimated by fresh AI runs.** Each gets only the brief and its own sheet. They may also see Ray's recent chat messages, which hold no records or scores for this area.

**Compared with records**
1. Main use, four groups: share right and the average of the four groups. Yonge-Eglinton got 97% and 83%.
2. Homes where a number is on record: typical miss, and the total. Yonge-Eglinton: 17%, and 9% low.
3. Jobs in the University of Toronto plan area against the City's 2025 survey: 22,890, of which institutions 17,960, shops, services and community 2,520, offices 2,360. Yonge-Eglinton: 10% low.
4. Confidence: high should be right more often than medium, and medium more than low.

**It holds up if** the jobs total and the homes total are both within 10%, and the four-group average is no more than 5 points below Yonge-Eglinton's. All results are reported either way.

**Background only:** homes and people beside the 2021 census, which is too old to grade 2026 buildings.

**Known difficulties:** university buildings have few public records; student residences are mostly not self-contained homes; many Annex houses are split into flats that may not be on any record.

## Changed before any AI run
- The City's 2026 outline file gives Robarts Library 222 m; the 2025 laser scan says about 66 m. General rule added to `shapes/merge.py`: if the 2026 file says a building got clearly taller but its own 3D file does not confirm it, keep the 2025 shape. At Yonge-Eglinton this would touch only four small shapes; that version was left as it is.
- Bigger buildings were split into 16 sheets instead of 8, so each run had about as many rows as at Yonge-Eglinton.

## Result
Does not hold up by these rules. Homes total met (9% low; later 10.2% low, a narrow miss, when the rule for choosing between home counts changed). Jobs missed (12% high). The four-group average missed (69% against 83%). All 20 runs opened only the brief and their own sheet. Details in `docs/Development.md`.

## Changed after grading
- Labels: a house is now up to 4 homes per address (was per joined building), and mixed now needs at least 20% homes and at least 20% work space (was 5% and 10%). See `ai/labels.py`. The AI's answers were not touched. Main use: 79% right before, 89% after; average of four groups 69% before, 74% after, still a miss (78% needed). Old scores are in `results-old-labels.json`.
- Setup 0.0.2 (December 30, 2026): new rules in `ai/Setup-0.0.2.md` in the main folder. The average of four groups went from 74.1% to 78.5%, almost only because 84 records were renamed. The pass marks were set before that, so this does not count as a pass. Old scores are in `ai/results-0.0.1.json`.
