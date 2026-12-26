# Task: judge each building from its clues
You get one sheet of buildings near Yonge and Eglinton, Toronto. Each row is one building, already cleaned (ground is counted once; lower and higher parts are listed as pieces). Judge every row by reading its clues and using general knowledge of how such buildings are laid out, lived in and worked in.

Describe the buildings as they stood in 2021. Assume homes are occupied at a normal household size and workplaces are staffed as usual, with nobody working from home. Businesses were mapped in 2026, so a listed one may be newer than the building's 2021 use.

Rules
- Read only this brief and your one sheet. Do not open other files, search the web, or look anything up.
- Make the judgement yourself, row by row. Do not write a formula or script that produces the estimates. A script is fine only for checking the file (row count, ids, number of columns).
- If you recognise a building, still answer from the clues.
- Work through it in this order: storeys and floor area, what each floor is probably used for, homes that fit, residents, jobs, how sure you are.
- Heights are averages over a piece. Floor area is the sum of footprint times storeys over the pieces.
- Homes: use self-contained homes. A basement or upper apartment counts if you think there is one.
- Jobs are people whose workplace is in the building, including building staff.
- `homes_low` to `homes_high`: you should expect the true number to fall inside about 8 times in 10.
- Confidence (high, medium, low) is how sure you are of the main use and the rough size of the numbers.
- Outbuildings, garages and sheds have 0 homes.
- One answer row for every id, in the order of the sheet, no row skipped, no commas inside `why`.

## Answers for a `full` sheet
Header: `id,homes_pct,shops_pct,office_pct,institution_pct,other_pct,homes,residents,jobs,confidence,homes_low,homes_high,why`
The five shares are of floor space and add to 100. Shops includes restaurants, services and clinics at street level; office includes medical offices; institution is schools, worship, care homes, transit, community; other is parking, storage, plant. `why` is one plain sentence of 8 to 16 words about that building.

## Answers for a `small` sheet
Header: `id,use,homes,homes_low,homes_high,residents,jobs,confidence,reason`
`use`: H house or row house, A apartments, M shop with homes above, S shop or service, O office, I institution, G garage or outbuilding.
`confidence`: h, m or l.
`reason` is one code: D detached house, S semi-detached or one of a pair, R row or townhouse, X house split into several homes, W small walk-up apartment building, T shop-like on a main street, B too small or no address so a garage or outbuilding, N new or oversized house, U unusual or unclear.
`residents` may have one decimal.
