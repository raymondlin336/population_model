# How records become a main use
Written December 26, 2026, before either area was scored again. Claude chose these rules unless marked (Ray).

1. **Which permits count**
	- Applied for from 2006 on (Ray, temporary), issued, and not cancelled
	- Left out: demolitions, signs, tents and other temporary structures, and new buildings not finished yet
	- Once a new building at an address is finished, older permits at that address no longer count, except those for the new building itself
2. **What a permit says**
	- Its structure type. If that is vague, such as "Multiple Use/Non Residential", the written proposed use, or the current use if that says "same"
	- Student residences, shelters and care homes count as institutions: shared living run by an organisation
	- Rooming houses count as houses. Hotels count as business
	- Parking, storage and unclear text say nothing
3. **Votes**
	- One vote per project, not per permit. Plumbing, heating and building permits for the same job share a number
	- Projects from 2017 on decide. Older ones only decide if there is nothing newer
	- A tie goes to the kind with the newest project
4. **Mixed**
	- At least 20% of all projects are for homes (house or apartment) and at least 20% for business. A "mixed use" permit counts for both
	- With a home count: at least 20% of projects are business or mixed
5. **Order**
	- A home count (rental, condo, community housing, finished new building) comes first: apartments, or mixed by rule 4
	- Then a City list of public places, which has one vote against the permits and wins ties up to 18 m
	- Then the permits
	- Then the child care list, using the type of building it names. It only decides if nothing else does, because a centre may rent one room. "House" and "Other" say nothing
6. **Unchanged:** house permits are ignored above 15 m or 1,500 m² of floor. Home counts are ignored above 400 m² per home. A school on the list needs over 600 m² of floor

# How records become a number of homes
Written December 26, 2026, before scoring again. Claude chose these rules. The AI's numbers play no part in them, but Claude had already seen some of the AI's answers for buildings where sources disagree, such as 20 Loretto Lane.

1. **Counts** come from the rental registry, condo registry, community housing list and finished new-building permits. A count above 400 m² of floor per home is not used (unchanged)
2. **When counts differ**, use the largest one that leaves at least 30 m² of floor per home. A list is more likely to miss part of a building than to count homes that are not there. If none leaves 30 m², use the largest; the shape is then out of date and is not graded (unchanged)
3. **Every count is shown** in the demo, and it says when the AI is within 10% of a count we did not use. The scores use only the count from rule 2
4. **May cover only part:** a building over 1,500 m² with more than 200 m² of floor per counted home is flagged. It still counts in the scores, because the rest may simply not be homes
5. **Houses:** a house type on a permit is an assumption, not a count. It is shown as assumed, never as an AI mistake, and stays out of the home scores (unchanged)

# What "How sure" means
Written December 26, 2026. Claude chose these rules. They only label answers and never change a record, an AI number or a score.

**Records.** Nobody has measured how often the records are right, so the demo shows how well they back each other up:
- Main use: "sources differ" if any source not used points to another use, "sources agree" if two or more fit, otherwise "one source". Homes, shops and offices all fit a mixed building; schools and other public places do not. A new-building permit and ordinary permits count as one source, because they come from the same City file. Every source counted has a lit badge
- Homes: counts agree when they are within 10% of each other. Counts from house types are assumed. Out-of-date and part-of-building flags come from the rules above

**AI.** Claude rates itself high, medium or low. One word covers main use and size, and it means different things for different buildings. So the demo shows its track record in the same neighbourhood:
- Main use: how often it matched the record in buildings with the same answer and the same rating. Mixed, shops and offices count as one group, as in the scores
- Homes: the typical miss in counted buildings with the same rating. Shown only when the AI says 5 or more homes
- Under 10 checked buildings, it says there are too few checks

# Changed in setup 0.0.2
December 30, 2026. Some low apartment records are renamed, and very crowded home counts are flagged. This happens when scoring and in the demo; `known.csv` still holds the records as first read. Rules in `ai/Setup-0.0.2.md`.
