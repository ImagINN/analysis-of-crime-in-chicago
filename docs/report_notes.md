# Notes for the report

Data: City of Chicago, "Crimes – 2001 to Present" (ijzp-q8t2), accessed 15 December 2026, records dated 2017-01-01 to 2024-12-31 (1,987,879 rows).

## Data quality decisions

- **Repeated case numbers (kept):** 476 records share 221 case numbers, and all of them are homicides. The portal's dataset description states that the data "reflects reported incidents of crime (with the exception of murders where data exists for each victim)". A homicide case with several victims therefore has one record per victim under the same case number (RD number). Each record has its own `id`, so all records are kept and nothing is dropped as a duplicate.
- **District `16` → `016`:** 16 records (beat 1614, W Higgins Rd, 2021–2023) had the district written without zero padding. They were recoded to `016`.
- **Districts `031` (86 rows) and `061` (1,807 rows), excluded from district comparisons:** these codes are not among Chicago's 22 police districts, and the portal gives no definition for them. `031` records cluster around O'Hare airport and the city's north-west boundary. `061` records all have beat `6100`, an "UNKNOWN AVE" address and no coordinates, and are mostly sexual offences and offences involving children. Because they cannot be assigned to a real district, they are left out of the district-level analysis and reported separately. They stay in the citywide monthly totals, since they are still reported Chicago incidents.
- **`CRIM SEXUAL ASSAULT` → `CRIMINAL SEXUAL ASSAULT`:** the same 12 IUCR codes (0261–0275, 0281, 0291) appear under both labels, and the old label is used until 2020. The two labels were merged under `CRIMINAL SEXUAL ASSAULT`.
- **Location descriptions:** 35 old/new spelling pairs (label scheme change around 2019–2020, e.g. `HOTEL/MOTEL` → `HOTEL / MOTEL`) merged; 195 → 160 distinct values. Map in `src/label_maps.py`.
