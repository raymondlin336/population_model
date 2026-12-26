# Similar projects

Searched 26 December 2026. Compared with our approach in [[Idea]], [[Development]] and [[Demo]]. Bangkok, Hachioji, OpenFACADES and Colouring London are already in [[Idea]] and left out here.

The five things we looked for:
1. A general AI model (not custom-trained) judging single buildings from clues
2. Homes, residents, jobs or floor space by use, per building
3. Public records per building, with estimates only filling the gaps
4. A confidence level or range per building
5. A public, clickable 3D map with estimate beside record

## Closest matches

Pages were opened and checked unless marked "search summary only".

| | Project | What it does | Matches | How it differs from ours |
|---|---|---|---|---|
| 1 | [BuildingSense](https://essd.copernicus.org/articles/18/2609/2026/essd-18-2609-2026.html) (2026 paper) | Gives Claude, Gemini and two other AI models clues about New York buildings: height, year built, location, nearby businesses, street and aerial photos. The AI picks one of 26 uses and explains why. Graded against city records | 1 | Main use only. No homes, people, jobs or floor shares. Lists confidence as future work |
| 2 | [2GIS Population](https://docs.2gis.com/en/pro/data/built-in/population) (commercial) | Residents and workers for each building, in nine countries including Russia, Kazakhstan and Uzbekistan. Residents come from apartment counts or floor area; workers from the businesses inside | 2 | Fixed rules, not AI judgement. Paid. Its page shows no confidence level and no split between record and estimate |
| 3 | [US National Structure Inventory](https://www.hec.usace.army.mil/confluence/nsi/technicalreferences/latest/technical-documentation) (US Army Corps of Engineers) | Free data on structures across the US: type of use, day and night population, estimated employees | 2, partly 3 | Spreads census totals over buildings with rules and some random assignment. Warns it is not checked building by building. No confidence field seen |
| 4 | [EUBUCCO v0.2](https://docs.eubucco.com/latest/) (open research data) | 322 million European buildings with use type, height and floors. Marks each value as real, merged or estimated | 3, 4 | Custom-trained models. No homes, people or jobs |
| 5 | [Replica Land Use](https://replica-data-docs.pages.dev/data_products/landuse/) (commercial, US) | Building floor area split by use, plus homes per property. Models the use where records are missing | 2, 3 | Works by property first, then buildings. Not described as using a general AI model. No confidence level on the page |
| 6 | [LandScan Mosaic](https://www.ornl.gov/news/ornl-releases-landscan-mosaic/) (Oak Ridge lab, US) | Worldwide population built up from estimated building use, floors and occupancy, with a confidence layer | Close to 2 and 4 | The [public version](https://gee-community-catalog.org/projects/landscan_mosaic/) is squares of about 90 m, not buildings. Trained models and simulation |
| 7 | [3D 15-minute city, Nanjing](https://ual.sg/publication/2026-cities-15-mc/2026-cities-15-mc.pdf) (2026 paper) | Works out what is on each floor of a building from business listings and land use, with floor area per use | Part of 2 | Language tools and rules, not a general AI model. No homes, residents or jobs per building found in it |
| 8 | [USA Population Estimator](https://googlemapsmania.blogspot.com/2026/01/estimating-population-with-openstreetmap.html) (hobby map) | Draw an area and get a population from OpenStreetMap buildings, with a confidence score | Close to 2 and 4 | One simple formula, and one total and score for the whole area. No records beside it |

**Toronto:** the closest found is Esri Canada's [Wynford Drive viewer](https://resources.esri.ca/analysis-modelling/exploring-redevelopment-in-the-wynford-concorde-area-of-toronto-using-a-custom-web-app), a 3D web map that estimates people, homes and jobs for redevelopment plans. It compares plans for a site, not estimates against records. The [Multiplex Tracker](https://open.toronto.ca/?p=4591) maps permits for small apartment buildings (search summary only).

## What still looks new
- No project found covers all five points.
- No project found has a general AI model estimating homes, residents, jobs and floor shares for each building.
- No public 3D map found shows an AI estimate beside the record for the same building.
- Each part exists somewhere, so "a new combination, as far as we found" is fair. "First" is not.

## What we could borrow
- **Street photos next (from BuildingSense).** With 26 uses to pick from, Claude was right 38% of the time with text and street photos, and 39% with aerial photos added. So aerial photos added little. One model given text only got 8%.
- **Clear definitions of each use (also BuildingSense).** Its biggest source of error was overlapping categories. Adding short definitions raised the best model from 43% to 47%.
- **Label every value (from EUBUCCO).** Show "on record" or "estimated" on each number, not just each building. It also runs its number models 10 times to get a range, like our idea of several AI runs.
- **Toronto's own floor space per worker.** The City publishes [typical figures](https://www.toronto.ca/wp-content/uploads/2024/02/8b6d-CityPlanning-Floor-Space-Per-Worker-Ratios.pdf): office 29 m², retail 28 m², industrial 85 m². Good for a simple jobs formula to test the AI against.
- **Plain warning (from the US inventory).** It calls itself modelled, not checked building by building. We should say the same.

The BuildingSense scores are not comparable with our 95.5% on main use. It has 26 uses and a sample balanced across them; ours is mostly houses.

## What we could not find or check
- **Statistics Canada:** its [Open Database of Buildings](https://www150.statcan.gc.ca/n1/pub/34-26-0001/342600012018001-eng.htm) has fields for building type and units, filled only from source data, and nothing found on people or jobs (search summary only; the site refused access).
- **European statistics offices:** no public counts of people or jobs per building found. The search was light.
- **Ecopia and CoStar:** no homes or people per building found for Ecopia, and no employee counts for CoStar (search summary only).
- **UrbanFootprint:** estimates homes, people and jobs per property in the US (search summary only; the method page would not open).
- **Overture:** its building data has no people or jobs that we found (search summary only).
- **One paper to read by hand:** [Beyond Prototypes](https://doi.org/10.1145/3765611.3815360) uses AI on public building records to work out floors and the use of each floor, for energy models. It could rank near the top (search summary only; the site refused access).
- Private company tools and work not in English could easily have been missed.
