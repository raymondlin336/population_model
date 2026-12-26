# Task: judge each building from its clues
You get one sheet of buildings near Spadina and Bloor, Toronto. Each row is one building, already cleaned (ground is counted once; lower and higher parts are listed as pieces). Judge every row by reading its clues and using general knowledge of how such buildings are laid out, lived in and worked in.

Describe the buildings as they are in **December 2026**. Business listings and licences are current.

Rules
- Read only this brief and your one sheet. Do not open other files, search the web, or look anything up.
- Make the judgement yourself, row by row. Do not write a formula or script that produces the estimates. A script is fine only for checking the file (row count, ids, number of columns).
- If you recognise a building, still answer from the clues.
- Work through it in this order: storeys and floor area, what each floor is probably used for, homes that fit, residents, jobs, how sure you are.
- Heights are averages over a piece. Floor area is the sum of footprint times storeys over the pieces.
- Homes: self-contained homes the building has, or will have once finished. A basement or upper apartment counts if you think there is one.
- Residents: people who live there now. Not every home has someone living in it: some are empty, between tenants, for sale or second homes. Allow for that as you think fits the building.
- Jobs: people whose workplace is in the building now, including building staff. Allow for some empty offices and shops. Count a person who sometimes works from home at their workplace.
- Unfinished buildings: some shapes were drawn from plans, and an open new-building permit may mean the building is not finished. But permits often stay open for years after people move in, so weigh the issue date against how long such a building takes to build. If you judge it unfinished, give the homes it will have, and 0 occupied, 0 residents and 0 jobs. If a low old shape has a recent permit, the site may be about to be rebuilt; describe the old building.
- `homes_low` to `homes_high`: you should expect the true number to fall inside about 8 times in 10.
- Confidence (high, medium, low) is how sure you are of the main use and the rough size of the numbers.
- Outbuildings, garages and sheds have 0 homes.
- One answer row for every id, in the order of the sheet, no row skipped, no commas inside `why`.

## Answers for a `full` sheet
Header: `id,homes_pct,shops_pct,office_pct,institution_pct,other_pct,homes,occupied_pct,residents,jobs,confidence,homes_low,homes_high,why`
The five shares are of floor space and add to 100:
- homes: self-contained homes and the halls and lobbies that serve them
- shops: shops, restaurants, banks, gyms, salons, street-level services
- office: offices, including medical and dental
- institution: schools, worship, care homes, transit, community, government services
- other: parking, storage, plant

`occupied_pct` is the share of homes with someone living there now, 0 to 100 (0 if there are no homes). `why` is one plain sentence of 8 to 16 words about that building.

## Answers for a `small` sheet
Header: `id,use,homes,homes_low,homes_high,residents,jobs,confidence,reason`
`use`: H house or row house, A apartments, M shop with homes above, S shop or service, O office, I institution, G garage or outbuilding.
`confidence`: h, m or l.
`reason` is one code: D detached house, S semi-detached or one of a pair, R row or townhouse, X house split into several homes, W small walk-up apartment building, T shop-like on a main street, B too small or no address so a garage or outbuilding, N new or oversized house, U unusual or unclear.
`residents` may have one decimal, and should allow for the chance that a home is empty.
