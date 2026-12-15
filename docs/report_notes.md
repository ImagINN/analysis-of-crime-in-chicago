# Notes for the report

Data: City of Chicago, "Crimes – 2001 to Present" (ijzp-q8t2), accessed 15 December 2026, records dated 2017-01-01 to 2024-12-31 (1,987,879 rows).

## Data quality decisions

- **Repeated case numbers (kept):** 476 records share 221 case numbers, and all of them are homicides. The portal's dataset description states that the data "reflects reported incidents of crime (with the exception of murders where data exists for each victim)". A homicide case with several victims therefore has one record per victim under the same case number (RD number). Each record has its own `id`, so all records are kept and nothing is dropped as a duplicate.
- **District `16` → `016`:** 16 records (beat 1614, W Higgins Rd, 2021–2023) had the district written without zero padding. They were recoded to `016`.
- **Districts `031` (86 rows) and `061` (1,807 rows), excluded from district comparisons:** these codes are not among Chicago's 22 police districts, and the portal gives no definition for them. `031` records cluster around O'Hare airport and the city's north-west boundary. `061` records all have beat `6100`, an "UNKNOWN AVE" address and no coordinates, and are mostly sexual offences and offences involving children. Because they cannot be assigned to a real district, they are left out of the district-level analysis and reported separately. They stay in the citywide monthly totals, since they are still reported Chicago incidents.
- **`CRIM SEXUAL ASSAULT` → `CRIMINAL SEXUAL ASSAULT`:** the same 12 IUCR codes (0261–0275, 0281, 0291) appear under both labels, and the old label is used until 2020. The two labels were merged under `CRIMINAL SEXUAL ASSAULT`.
- **Location descriptions:** 35 old/new spelling pairs (label scheme change around 2019–2020, e.g. `HOTEL/MOTEL` → `HOTEL / MOTEL`) merged; 195 → 160 distinct values. Map in `src/label_maps.py`.
- **Missing location description (10,996 rows, 0.55%):** set to `UNKNOWN`.
- **Crime-type grouping:** the 12 primary types with at least 1% of incidents keep their own label; the other 20 types (3.9% of incidents) are grouped as `OTHER (GROUPED)` in segment charts.
- **Estimated dates:** 6,939 records (0.35%) are dated on the 1st of a month at 00:00, mostly deceptive practice and theft with an estimated start date. The 1st of the month has about 846 records per day against 675 on other days. A monthly grain avoids this daily artefact.
- **Time index:** all 2,922 days and 96 months have records; no gaps to fill.
- **Outlier screening:** no month lies outside the IQR bounds of the 96-month series (bounds 12,831–28,904), so there are no monthly data errors. Anomalies are assessed on deviations from the seasonal expectation instead.

## Definitions

- **Target:** number of reported incidents per calendar month (count).
- **Periods:** pre-COVID 2017–2019 (36 months), COVID 2020–2021 (24 months), post-COVID 2022–2024 (36 months).
- **Arrest share / domestic share:** arrests (or domestic-flagged incidents) in a period divided by all incidents in that period, × 100.

## Key findings (Stage 3, notebooks 04 and 05)

- Mean monthly incidents: 22,238 (pre-COVID) → 17,632 (COVID, −20.7%) → 21,227 (post-COVID, −4.5% vs pre-COVID). Per-day counts give the same changes (−20.8%, −4.6%).
- Seasonality: July peak, February trough, swing of about 5,500 incidents; same shape in all periods (STL, period 12).
- Anomaly rule: z = (observed − 2017–19 same-month mean) / SD of 2017–19 deviations (542); |z| > 3. Flags every month from March 2020 to August 2022 (30 months) plus three marginal months in 2023–24. Deepest: April 2020, −39%, z = −15.4. Thresholds 2.5 and 3 give the same months; STL-remainder rule flags only April 2020.
- April 2020 breakdown: theft, battery and narcotics are more than half of the drop; narcotics −84%; weapons violations +7% (only increase).
- Pre → COVID (−4,606/month): theft −1,914, battery −709, narcotics −583; weapons violations +268.
- Pre → post (−1,011/month): motor vehicle theft +1,170 (+139%), weapons violations +243 (+53%), assault +184; narcotics −671 (−60%), theft −533, battery −476, burglary −302.
- Districts: COVID drop largest in districts 1 and 18 (downtown); by 2022–24 districts 11 and 7 remain 20–30% below pre-COVID, districts 12, 19 and 2 are above it.
- Arrest share 20.4% → 12.6%: crime-mix effect −2.6 pp, within-group effect −5.1 pp. Domestic share 19.2% → 22.3% (COVID) → 18.3%.
- Location: RESIDENCE down and APARTMENT up after 2020; may partly be a labelling shift between two similar labels.
- Driver robustness: single-year comparisons rank crime groups like the period means (Spearman 0.91 and 0.90).
