# Census-only estimate: rules
Written before any result was seen.

**Area:** buildings within 1.5 km of Eglinton station. **Baseline:** 2021 census homes and people for whole census tracts (a few thousand people), spread inside each tract with no AI. A tract that crosses the circle is spread over all of it first.

**Three ways to spread**
1. *Even over land:* every square metre of the tract gets the same. Areas only, no per-building number.
2. *By footprint:* each building gets a share by its ground area.
3. *By floor area:* each building gets a share by footprint x storeys (average height / 3 m). The strongest, so this is the main baseline.

The census does not say what a building is used for, so offices and shops get homes too. That is part of what is being tested.

**Checks**
- Homes and people in small census areas (dissemination areas) with at least half their land in the circle: average miss.
- Homes in buildings on the City's rental registry: median percent miss, and how many are within 25%.
- Against the AI, only where AI estimates already exist (the Davisville demo): the same small areas and the same rental buildings for both. The baseline gets a head start there, because its tract totals are already right and the AI saw no census numbers.

All three are reported, better or worse for the AI.
