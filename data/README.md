# Analysis inputs and data dictionary

The 2022–2025 snapshot contains the counts needed to recalculate district scores, property comparisons and 2025 holdouts. The notebook reads only these eight inputs. It does not read the published dashboard outputs as inputs.

| File | Grain and fields |
|---|---|
| district_month.csv | 2,832 district-months (59 × 48). `boro_cd` is the district key. `calls` counts rodent complaints, `sightings` is the rat-sighting subset, `visits` counts initial inspections, `positives` counts visits with rat findings and `missing_bbl` counts visits lacking a tax-lot ID. |
| districts.csv | District key and display name. |
| population.csv | 2020 population and occupied housing units per district. Annual rates divide pooled counts by four and then by the chosen denominator. |
| boundaries.geojson | 59 district geometries with only the district key in properties. The notebook joins metrics at export. |
| quality.csv | Citywide visits and positives under three repeated-ID treatments. The same borough-label conflict count appears in each row. Use it once. |
| lot_frequency.csv | Four-year frequency distribution of lots with positive findings. `findings` is the per-lot count, `lots` is the number of lots and `visits` their combined inspections. |
| lot_history.csv | Groups by 2022–2024 finding count and historical top-fifth membership. −1 means no prior visit and 0 means visits without positives. `lots` counts group members, `tested` counts lots visited in 2025, and `visits` and `positives` count 2025 events. The −1 group includes only lots observed in 2025. |
| rmz_official_summary.csv | Half-year zone totals for initial inspections and active rat signs. Sum counts by year before dividing. |

## How the snapshot was prepared

The project cleaning log records 153,907 NYC 311 rodent complaints and 623,663 initial inspections during 2022–2025 before geographic exclusions. Removing 493 complaints and 16,300 inspections outside valid district codes left 153,414 complaints and 607,363 inspections. The inspection source identifier recorded in the project is `p937-wjvj`. The reference population comes from NYC Planning’s 2020 Census district profiles. The zone comparison uses NYC Health mitigation-zone statistics. District labels and geometry come from the earlier collaborative project. The original boundary download and complete source retrieval history are unavailable.

The optional [preparation script](../scripts/prepare.py) checks calendar fields and duplicate rows, then aggregates the cleaned records. Geographic analyses use district codes for borough assignment. Property analyses exclude missing borough-block-lot identifiers (BBLs). For each ranking period, sort affected lots by descending positive count and then ascending BBL. Put the first 20% rounded up in the top group before discarding identifiers. This preserves the cutoff when ties cross it. Some rare count groups represent a single lot. No lot IDs, addresses, event timestamps or property coordinates are included.

The property test baseline uses 140,262 visits with BBLs in 2025. The district test uses visits outside nine mapped mitigation districts. These differ from the citywide 140,984 visits. Districts approximate zone boundaries. Neither test estimates a causal effect.

## Optional rebuild from cleaned records

Maintainers with the following local inputs can run `python scripts/prepare.py . build/inputs` from the original project root and compare the result to this folder. The public run does not require this step.

- `tableau_data/` — complaints_clean.csv, inspections_initial_YYYY.csv for each year from 2022 through 2025, cd_population_2020.csv and rmz_official_summary.csv
- `presentation_data/` — 01_districts.csv and 01_district_map.geojson

The public snapshot supports recalculation from grouped counts. It cannot independently audit individual job IDs, the original exclusions or BBL tie ordering. A new source vintage may change the results and requires reviewing narrative figures, reference exports and Tableau snapshots together.
