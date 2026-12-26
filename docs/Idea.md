# The idea

An AI-driven estimate of detailed city statistics, such as population and employment, down to each building. It uses clues such as footprint, height, names, the homes and businesses there, images and street view. It complements incomplete public records and surveys. (Ray's pitch, still being worked out.)

The first version is [[Demo]], the area around Yonge and Eglinton in Toronto. This grew out of earlier work on predicting transit ridership, which did not pan out; those notes are in the GeneralPlanning vault.

## Why it is useful
The real answers are scattered, locked up or confidential. In Toronto:

| Information                | Who has it                           | Who else can get it                           |
| -------------------------- | ------------------------------------ | --------------------------------------------- |
| Use, size, number of homes | MPAC, the property assessment agency | Cities, under licence; firms can buy extracts |
| People per building        | Statistics Canada                    | Public gets area totals only (not looked up)  |
| Jobs per workplace         | City of Toronto's yearly survey      | Only summaries found                          |

City planners need this least. It should help outsiders most: transit advocates, students, journalists, small non-profits and consultancies, and cities where good records do not exist. This is not proven yet.

## Use cases (proposed, not decided)
It suits questions that add up a group of buildings, not ones that need a single building to be right.

- **Who can walk to this station or stop?** Claude's pick to lead with. Census areas do not line up with a walking circle; buildings do.
- **Cities with poor building records.** Biggest need, untested.
- **Is this a good spot for a shop or clinic?**
- **Realistic cities for games and simulations.**

## Not counted (maybe later)
- Empty homes, offices and shops: everything is treated as full.
- Whether residents have jobs, and working from home.
- Change over time, including time of day.

It also does not predict ridership.

## Who has done something similar
Parts of this exist, so do not claim to be first. A limited search found no project with all of it together.

- More in [[Similar projects]].
- [Bangkok](https://doi.org/10.3390/rs17071204) and [Hachioji, Japan](https://doi.org/10.3390/rs16213922): use and residents per building. The closest matches.
- [OpenFACADES](https://arxiv.org/abs/2504.02866): AI describes buildings from street photos.
- [Colouring London](https://www.ucl.ac.uk/bartlett/casa/research-projects/2018/mar/colouring-london): volunteers fill in facts about buildings.
