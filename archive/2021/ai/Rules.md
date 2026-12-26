# AI estimates for the whole circle: rules
Written before any estimate existed.

**Who gets estimated:** all 8,412 buildings, all fresh, all with the same clues. Separate Claude runs, each given only its own sheet.

**The AI sees:** footprint and height of each part, lots covered, touching buildings, addresses, place names, mapped businesses (OpenStreetMap, 2026), business licences (issued by 2021).
**It does not see:** any baseline fact, census counts, city job counts, earlier estimates, or how earlier estimates scored.

**Two kinds of sheet**
- *House-sized* (under 450 m² of floor, under 13 m, no business, licence or place name, at most 3 addresses): short answers and a reason picked from a list. The AI may still say apartment, shop or garage.
- *Everything else:* full answers with shares of floor space and a written reason.

**Grading**
1. Main use against the baseline, in four groups (house, apartment, business or mixed, institution). Plain share right, and the average of the four groups so houses do not decide everything.
2. Homes in buildings with a counted number of homes (registries and new-building permits), leaving out places where the city model still shows an older building: typical (median) miss, share within 25%, how many too low.
3. Homes and people in small census areas: total miss as a share of the real total. Only areas with at least 98% of their floor area inside the circle count, because the AI has no buildings beyond it (settled before any answer was read).
4. Confidence: high answers should be right more often than medium, and medium more than low, on check 1.

**Compared with:** floor area / 90 m² = homes (13 m or taller, one home otherwise), and census totals spread by floor area.

**Good enough** (Ray): area totals within 10%. All results are reported, better or worse.

**Jobs** can be checked in one place only: Mount Pleasant West, where the City counted 13,311 jobs in 2011. Within 25% counts as fine, because the count is ten years older.

**Changed after the first grading:** the map showed that some records were filed wrongly. A tower or office block with a church or school listed in it was called an institution, and one tower a house. In the baseline a listing now counts as one vote beside the permits. This changed 17 buildings and moved the AI's main-use score from 95.9% to 96.4% (average of the four groups: 78% to 83%). No AI answer was changed.
