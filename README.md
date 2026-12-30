# What is inside every building?

Pick any building in a city. What is it used for? How many homes are in it, how many people live there, and how many work there? In Toronto, public records answer only part of that. This project asks an AI to fill the gaps from clues such as size, height, address and nearby businesses, then checks its answers against the records it never saw.

It covers two 1.5 km circles in Toronto, as of December 2026:

- **Yonge and Eglinton:** 8,466 buildings
- **Spadina and Bloor:** 6,661 buildings, as a test of whether the method works somewhere new

It works well for houses and for totals over a whole area. It is much less reliable for a single building, and it did worse in the second neighbourhood. The misses are listed below.

![Side by side: public records on the left, the AI estimate on the right](docs/images/side-by-side.jpg)

*Side by side at Yonge and Eglinton. White buildings on the left have no recorded use.*

![Combined view](docs/images/combined.jpg)

*Combined. Strong colours are on record, pale colours are the AI filling the gaps.*

![A building the AI judged well](docs/images/building-match.jpg)

*A good one: 131 Bloor St W has 157 homes on record, and the AI said 158.*

![A building the AI got wrong](docs/images/building-miss.jpg)

*A miss: the AI saw only offices and shops at 1944 Yonge St. The rental registry lists 102 homes.*

![The list of sources checked for one building](docs/images/sources-checked.jpg)

*Each building shows which of 11 record sources mention it and which one set the answer.*

![Spadina and Bloor](docs/images/spadina-bloor.jpg)

*The second neighbourhood, Spadina and Bloor.*

## Open the demos

In your browser: **[raymondlin336.github.io/population_model](https://raymondlin336.github.io/population_model/)**

Or on your own computer, with nothing to install. Download or clone the folder, then open these in a browser:

- `demo/index.html` for Yonge and Eglinton
- `areas/spadina-bloor/demo/index.html` for Spadina and Bloor

Drag to move, scroll to zoom, right-drag to rotate, and click a building for details.

## How it works

1. **Shapes.** Clean up the City's 3D model so that each building is counted once.
2. **Records.** Attach what public records say: rental and condo registries, community housing, building permits, and City lists of schools, libraries and so on. A building with no record stays "unknown". These records are both the baseline and the answer key.
3. **Clues.** Write one row per building: size, height, addresses, mapped businesses, licences, and whether a new-building permit is still open. Recorded uses, home counts, census counts and job counts are left out.
4. **AI.** Separate Claude runs each get the instructions and their own sheet of rows. They give floor space by use, homes, people, jobs, a confidence level and a reason.
5. **Grading.** Compare the answers with the records, and with the City's job survey for the area. The grading rules were written before the estimates. Later changes to them are listed with their effect.

This is AI setup **0.0.2**. It uses the same AI answers as 0.0.1 and changes how they are labelled and checked: [ai/Setup-0.0.2.md](ai/Setup-0.0.2.md).

## Results

| | Yonge and Eglinton | Spadina and Bloor |
|---|---|---|
| Jobs in the plan area, against the City's 2025 survey | 28,840 against 31,950: **10% low** | 25,748 against 22,890: **12% high** |
| Homes, in buildings with a count | 22,898 against 25,148: **9% low** (187 buildings) | 13,668 against 15,221: **10.2% low** (163 buildings) |
| Homes in one building, typical miss | 17% | 30% |
| Same, using floor area / 90 m² | 20% | 32% |
| "Likely" range holds the counted homes (aim: 80%) | 83% | 81% |
| Main use matches the record | 97% of 3,483 | 91% of 3,440 |
| Main use, average of the four types | 81% | 79% |
| Same, before we renamed some records | 80% | 74% |

**About the last two rows.** In 0.0.2 we renamed 8 and 84 records of low apartment buildings to match how we name the AI's answers: small community townhouses are houses, and apartments with a business inside are mixed. Nearly all of the gain comes from that, not from a better AI. It also uses business listings the AI saw, so those records are not fully independent.

**The simple formula is close behind.** On homes per building the AI's lead over floor area / 90 m² is small enough to be luck. The AI's totals are closer in these two places, but in a bigger test elsewhere in Toronto the formula's was. The AI also gives use, people, jobs and a reason. Earlier versions of this page said the formula missed by 31% and 50%. That was unfair: we had given it one home for every building under 13 m.

The job areas are the Yonge-Eglinton and University of Toronto plan areas. The first covers 99% of the AI's jobs in its circle. The second covers only 24%, so most jobs at Spadina and Bloor, including the hospitals and Bay Street offices, have no recent count to compare with.

Main use, by type:

| | Yonge and Eglinton | Spadina and Bloor |
|---|---|---|
| House | 2,995 of 3,001 | 2,335 of 2,379 |
| Apartment | 198 of 235 | 129 of 218 |
| Business or mixed | 150 of 195 | 477 of 599 |
| Institution | 32 of 52 | 188 of 244 |

It does tend to know when it is unsure. Main use was right for over 99% of high-confidence answers, 92% of medium and 71% of low at Yonge and Eglinton. At Spadina and Bloor it was 96%, 93% and 61%.

### What it got wrong

- **The second neighbourhood missed the pass marks set in advance.** Jobs were 12% off against a 10% mark, and main use fell too far behind Yonge and Eglinton. Homes met the mark at first (9.3%), then just missed it (10.2%) after a better rule for choosing between sources that disagree. The renamed records in 0.0.2 do not turn this into a pass.
- **97% flatters it.** Most of the checked buildings are houses, which are easy. That is why the average of the four types is shown too.
- **Apartments at Spadina and Bloor are the weakest spot:** only 129 of 218 were labelled as apartments.
- **It guesses too few homes:** too low in 141 of 187 counted buildings, and in 115 of 163.
- **Its own "likely" ranges were too narrow.** They were meant to hold the true number of homes 80% of the time and managed about 65%. We now stretch them to 1.65 times as wide. That number was picked using these buildings among others; in new places it held 77% to 81%.
- **Some counts look too big for their building:** 5 and 10 of them leave under 45 m² of floor per home, so they may include a neighbour. Without them the homes totals are 8% low in both places.
- **Kinds of jobs can be far off even when the total is close.** Offices were 21% low at Yonge and Eglinton. At Spadina and Bloor it found 616 jobs in shops, services and community against 2,520.
- **It called some occupied buildings unfinished,** such as 105 Eglinton Ave E, a registered condo since 2017.
- **Extra clues did not pass.** Street photos and Overture business listings were each tried, and each missed the pass mark written beforehand.
- **The 2021 version,** the only fair check against a census so far, came out 5% high on homes and 14% high on people.

### What it does not do

- It is a demo, not an official count, and single buildings can be badly wrong.
- People and jobs in one building cannot be checked: no open data was found for them.
- Homes and people for whole areas cannot be graded for 2026 until the census counts start coming out on February 10, 2027.
- The records have mistakes too, so a "miss" is sometimes the record's fault.
- The AI runs were not perfectly sealed off: they could see some of the owner's recent chat messages, though none held records or scores for the main runs.
- It does not estimate age, income or whether residents have jobs, and it does not predict transit ridership.

More detail is in [docs/Development.md](docs/Development.md) and [docs/Demo.md](docs/Demo.md).

## Rebuild it

You need Python 3.13. On Windows:

```powershell
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
```

**Grade the AI again.** This needs no downloads, because the cleaned shapes, records and AI answers are included:

```powershell
.venv/Scripts/python -W ignore -I -X utf8 ai/score.py
```

**Rebuild the demo page.** Fetch the streets and parks once, then export:

```powershell
mkdir data/raw/clues
.venv/Scripts/python -W ignore -I -X utf8 ai/fetch.py roads
.venv/Scripts/python -W ignore -I -X utf8 demo/export.py
```

For Spadina and Bloor, run the same scripts from `areas/spadina-bloor`, with `../../` in front of the paths.

**Start from raw data.** This needs about 1 GB of downloads into `data/raw`, which are not in this repository:

| Script | What it downloads |
|---|---|
| `shapes/fetch.py` | City 3D models. Unpack `mp26.zip` yourself |
| `census/fetch.py ct`, `da`, or a ward number | Census areas and counts, or that ward's addresses |
| `baseline/fetch.py active`, `cleared-a` to `cleared-d` | Building permits |
| `baseline/fetch.py <dataset name>` | City lists, such as `places-of-worship` |
| `ai/fetch.py osm`, `roads`, or `lic` and a ward number such as `lic08` | Businesses, map background, licences |

Some files have no download script here and must be fetched by hand from the [City's open data site](https://open.toronto.ca): property boundaries (`pb.gpkg`), the rental registry (`rental.json`) and the condo registry. Then run, in order: `shapes/merge.py <unpacked 3D folder>`, `shapes/buildings.py`, `baseline/match.py`, `ai/score.py`, `demo/export.py`.

New AI answers are not part of this: they came from giving `ai/Brief.md` and one sheet from `ai/sheets` to each Claude run. The photo trial also needs your own Mapillary token in `access_token.txt`.

## Folders

| Folder | What is in it |
|---|---|
| `demo` | The Yonge and Eglinton page and the script that builds it |
| `shapes` | Download, clean and join the building shapes |
| `baseline` | Public records matched to buildings, and the rules for reading them |
| `ai` | Instructions, clue sheets, answers, grading and results |
| `census` | A simple estimate with no AI, for comparison |
| `areas/spadina-bloor` | The second neighbourhood: its settings, data, results and demo |
| `trials` | The street photo and Overture tests |
| `archive/2021` | The earlier version, checked against the 2021 census |
| `docs` | Notes. The folder is also an Obsidian vault, so some links look like `[[this]]` |

## Data and licences

- City of Toronto open data: contains information licensed under the [Open Government Licence – Toronto](https://open.toronto.ca/open-data-license/).
- Census: adapted from Statistics Canada, 2021 Census, under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/reference/licence). This does not mean Statistics Canada endorses this project.
- Businesses, streets and parks: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the Open Database Licence (ODbL).
- Business listings in one trial: [Overture Maps Foundation](https://docs.overturemaps.org/attribution/). The matched listings are not included.
- Street photos in one trial: [Mapillary](https://www.mapillary.com). The photos and the list of who took them are not included.
- 3D graphics: [three.js](https://threejs.org), MIT licence.

No licence has been chosen for the code in this repository yet.
