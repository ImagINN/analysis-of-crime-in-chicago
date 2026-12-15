# Notes for the report

Data: City of Chicago, "Crimes – 2001 to Present" (ijzp-q8t2), accessed 15 December 2026, records dated 2017-01-01 to 2024-12-31 (1,987,879 rows).

## Data quality decisions

- **District `16` → `016`:** 16 records (beat 1614, W Higgins Rd, 2021–2023) had the district written without zero padding. They were recoded to `016`.
- **Non-standard districts `031` (86 rows) and `061` (1,807 rows):** not among Chicago's 22 police districts. `031` records cluster around O'Hare airport and the city's north-west boundary; `061` records all have beat `6100`, an "UNKNOWN AVE" address and no coordinates (mostly sexual offences and offences involving children). The portal gives no official definition, so these are reported separately and excluded from district comparisons.
- **`CRIM SEXUAL ASSAULT` → `CRIMINAL SEXUAL ASSAULT`:** the same 12 IUCR codes appear under both labels; the old label is used until 2020. Merged.
- **Location descriptions:** 35 old/new spelling pairs (label scheme change around 2019–2020, e.g. `HOTEL/MOTEL` → `HOTEL / MOTEL`) merged; 195 → 160 distinct values. Map in `src/label_maps.py`.
- **Repeated case numbers:** 476 records share 221 case numbers, all homicides. The portal states homicides have one record per victim, so all records are kept.
