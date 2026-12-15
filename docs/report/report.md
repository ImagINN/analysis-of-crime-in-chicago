---
title: "Reported Crime in Chicago Before, During and After the COVID-19 Pandemic: A Monthly Time-Series and Segment Analysis, 2017–2024"
subtitle: "DATS5008 Business Intelligence and Data Virtualization – Final Assignment"
---

<div class="cover-meta">

**Student name:** [Your name]  
**Student ID:** [Your student ID]  
**Word count:** [WORD_COUNT] (excluding references, captions, tables and appendices)  
**Tool:** Python 3.13 (pandas, NumPy, matplotlib, statsmodels, SciPy); all results produced by the notebooks in the project repository.

**Research question:** *How did the monthly number of reported crimes in Chicago change before (2017–2019), during (2020–2021) and after (2022–2024) the COVID-19 pandemic, and which crime types and police districts are associated with the most important changes?*

</div>

# 1. Introduction

Crime counts are one of the most closely watched operational indicators of a city: police use them to allocate patrols and investigators, and councils use them to judge public-safety policy. What matters is how the count moves over time and which offences and areas drive that movement.

The COVID-19 pandemic created an unusual natural experiment for this indicator. In Illinois a stay-at-home order took effect on 21 March 2020, schools and offices closed, and the daily movement of people through streets, shops, public transport and workplaces changed abruptly. Routine activity theory predicts that crime follows these movements, because a crime needs a motivated offender, a suitable target and the absence of a capable guardian at the same place and time (Cohen & Felson, 1979). When people stay at home, opportunities for theft in shops and on the street fall, while opportunities for offences at home may rise. Early studies of US cities found sharp but uneven falls in many crime types in spring 2020 (Ashby, 2020; Abrams, 2021), and a community-level study of Chicago showed that the change differed strongly between crime types and areas (Campedelli et al., 2020). Most of this work covers only the first months of the pandemic. Less is known about what happened afterwards: did reported crime return to its old level and structure, or did the pandemic leave a lasting change?

This study uses the City of Chicago's open crime records to describe the full cycle from 2017 to 2024. The **target outcome** is the number of reported crime incidents per calendar month. Its temporal behaviour matters because a lasting level shift or a changed mix of offences has different operational consequences (for example, for investigative units and prevention campaigns) than a short shock. Four categorical variables are used as candidate explanations of change: **primary crime type**, because offences depend on different routine activities; **police district**, because the pandemic changed activity unequally across the city (downtown versus residential areas); and the **arrest** and **domestic** flags, because they describe how incidents are resolved and whether they occur within households. Location description is used as a supporting variable.

The expected contribution is a reproducible, descriptive account of the level, timing and composition of the change, separating a temporary shock from lasting shifts.

# 2. Methods

## 2.1 Data source and scope

The data come from the City of Chicago Data Portal dataset *Crimes – 2001 to Present* (identifier `ijzp-q8t2`), extracted by the Chicago Police Department from its CLEAR system and published as open data. The records for 2017–2024 were downloaded through the portal's public API on 15 December 2026 by `scripts/download_data.py` (1,987,879 records). The portal shows addresses only at block level and does not contain names or other personal identifiers; the analysis uses only aggregated counts, and coordinates and block addresses are dropped. Because the dataset is updated daily and old records can be reclassified, the access date is part of the result.

The **observation unit** is one reported incident. The portal documents one exception: homicides have one record per victim. The **time variable** is the incident `date` (date and time of occurrence, "sometimes a best estimate" according to the portal). The **time grain** is the calendar month, January 2017 to December 2024, giving 96 time points: 36 pre-COVID months (2017–2019), 24 COVID months (2020–2021) and 36 post-COVID months (2022–2024). The periods use whole calendar years so that each contains complete seasonal cycles.

**Table 1.** Variables used in the analysis.

| Variable | Type | Role | Reason for selection |
|---|---|---|---|
| `date` → month | Date/time | Time index | Monthly grain removes day-level noise and estimated dates |
| Incident count | Count | Target | Number of reported incidents per month |
| `primary_type` → crime group | Categorical (13 groups) | Driver | Offences depend on different routine activities |
| `district` | Categorical (22 districts) | Driver | Pandemic changed activity unequally across the city |
| `arrest` | Binary | Driver / secondary outcome | Resolution of incidents; sensitive to crime mix |
| `domestic` | Binary | Driver / secondary outcome | Offences within households (Illinois Domestic Violence Act) |
| `location_description` | Categorical (160 values) | Supporting | Where incidents take place (street, home, shop) |

## 2.2 Cleaning and aggregation

Table 2 summarises the data-quality checks and the decision taken for each. No record ids are duplicated. Repeated case numbers are all homicides and, following the portal documentation, are kept as separate victims. Three labelling problems were corrected: a district written without zero padding, an old primary-type label used for the same IUCR offence codes as `CRIMINAL SEXUAL ASSAULT`, and 35 location descriptions whose spelling changed around 2019–2020 (195 → 160 values). The district codes `031` (around O'Hare airport) and `061` (unknown address, no coordinates) are not among Chicago's 22 police districts and have no documented meaning; they remain in the citywide totals but are excluded from district comparisons.

The time index is complete (all 2,922 days and 96 months have records). At day level, 0.35% of records are dated on the 1st of a month at 00:00, mostly fraud and theft with an estimated start date; aggregating to months removes this artefact. An IQR screen of the monthly totals (bounds 12,831–28,904) found no month that looks like a recording error. Leakage is not a concern because no predictive model is fitted.

For readability, the 12 primary types with at least 1% of all incidents keep their own label and the remaining 20 types (3.9% of incidents) are combined as "Other (grouped)".

**Table 2.** Data-quality checks and decisions.

| Check | Result | Decision |
|---|---|---|
| Records downloaded (2017–2024) | 1,987,879 | Portal API, accessed 15 Dec 2026 |
| Duplicate record ids / out-of-period records | 0 / 0 | None to remove |
| Repeated case numbers (homicide victims) | 476 records, 221 cases | Kept: one record per victim |
| District written as `16` | 16 | Recoded to `016` |
| District outside the 22 police districts (`031`, `061`, missing) | 1,894 | Kept in totals; excluded from district comparisons |
| Old label `CRIM SEXUAL ASSAULT` | 3,845 | Merged into `CRIMINAL SEXUAL ASSAULT` |
| Old location spellings (35 pairs) | 146,509 | Merged into the newer label |
| Missing location description | 10,996 (0.55%) | Set to `UNKNOWN` |
| Missing coordinates | 35,735 (1.80%) | Not used |
| Days / months without records | 0 / 0 | Time index complete |
| Records dated 1st of month at 00:00 | 6,939 (0.35%) | Monthly grain avoids the daily spike |
| Months outside IQR bounds | 0 | All months kept |
| Final analysis records | 1,987,879 | 96 monthly time points |

## 2.3 Derived metrics

- **Monthly incidents** $y_t$: number of records with `date` in month $t$. Incidents per day ($y_t$ divided by the days in the month) is used where month length could distort a comparison.
- **Period mean**: the mean of $y_t$ over the months of a period. Changes between periods compare period means, because the periods have different lengths.
- **Rolling means**: a 12-month trailing mean, $\frac{1}{12}\sum_{k=0}^{11} y_{t-k}$, which averages exactly one seasonal cycle and therefore shows the underlying level; and a 3-month centred mean, which keeps the seasonal shape but smooths month-to-month noise.
- **Period-over-period change**: year-over-year change $\text{YoY}_t = (y_t - y_{t-12}) / y_{t-12} \times 100$, which compares like with like and cancels seasonality; month-over-month change $(y_t - y_{t-1}) / y_{t-1} \times 100$ is reported only as a contrast because it is dominated by the seasonal cycle.
- **Arrest share / domestic share**: arrests (or domestic-flagged incidents) in a period divided by all incidents in that period, × 100.
- **Seasonal decomposition**: STL with a 12-month period and robust fitting (Cleveland et al., 1990) splits $y_t$ into trend, seasonal and remainder components.

## 2.4 Anomaly rule

For each month the expected value is the **pre-COVID seasonal baseline** $b_t$, the mean of the same calendar month in 2017–2019. The deviation $d_t = y_t - b_t$ is standardised with the standard deviation of the deviations in the baseline years themselves: $z_t = d_t / \text{sd}(d_{2017\text{–}2019})$. A month is anomalous when $|z_t| > 3$, i.e. when it departs from the expected level by more than three times the normal year-to-year variation. Using only the pre-COVID years to set the scale stops the COVID months from inflating their own threshold. The deepest anomalous month is then broken down by crime group against each group's own baseline.

## 2.5 Driver analysis

The driver analysis is a decomposition-style grouped analysis rather than a predictive model. For a segment $g$ (a crime group or a district) and two periods A and B, the **contribution** is $\Delta_g = \bar{y}_{g,B} - \bar{y}_{g,A}$, the change in the segment's mean monthly incidents. Because the segments partition the total, the contributions add up exactly to the change in the citywide mean. The **relative change** $\Delta_g / \bar{y}_{g,A}$ shows how strongly each segment changed. A decomposition path then follows the overall change to the largest contributing crime groups and, within each of these, to the districts that contribute most. For the arrest share, a mix-standardisation separates the effect of the changed crime mix (post-COVID mix with pre-COVID arrest rates per group) from changes within groups.

## 2.6 Robustness checks

Three choices were varied: the anomaly threshold (|z| > 2, 2.5 and 3) and the anomaly method (an STL-remainder rule on the full series); the rolling window (6, 12 and 24 months) and the grain (incidents per month versus per day); and the comparison window for the driver ranking (period means versus the single years 2019 → 2021 and 2019 → 2024, compared with Spearman's rank correlation).

# 3. Results

## 3.1 Time-series profile

Figure 1 shows the 96 monthly totals. In 2017–2019 the series is stable around a mean of 22,238 incidents per month. It falls abruptly in spring 2020, stays low through 2021 (mean 17,632) and rises again from 2022. The post-COVID mean (21,227) remains below the pre-COVID level. Annual totals are shown in Appendix Figure A1.

![Monthly reported incidents with period means.](../../exports/figures/fig01_monthly_incidents.png)

*Figure 1. Monthly reported incidents in Chicago, January 2017 – December 2024. Dashed lines are period means; the grey band marks the COVID period. The level drops by about a fifth in 2020 and has not fully returned by 2024.*

The STL decomposition (Figure 2) separates this level shift from seasonality. The trend falls from about 22,000 incidents per month in early 2017 to a minimum of about 17,300 in December 2020 and recovers to about 21,300 by December 2024. The seasonal component is strong and regular: July is the peak and February the trough, with a swing of about 5,500 incidents. The remainder is small except for a large negative value in April 2020, the first full month of the stay-at-home order.

![STL decomposition.](../../exports/figures/fig04_stl_decomposition.png)

*Figure 2. STL decomposition (period 12, robust). The trend shows a level shift in 2020 and a gradual recovery; the seasonal pattern is stable; the remainder spikes only in April 2020.*

Figure 3 compares the average seasonal profile of the three periods using incidents per day, so that February's shorter length does not create a false dip. The shape is the same in all periods, but the whole COVID curve is lower, with an extra dip in April that reflects 2020. The post-COVID curve is close to the pre-COVID curve in autumn but lower in the first half of the year.

![Seasonal profile by period.](../../exports/figures/fig03_seasonal_profile.png)

*Figure 3. Mean incidents per day by calendar month and period. Seasonality is unchanged; the COVID period is lower in every month.*

## 3.2 Smoothing and period-over-period comparison

The 12-month trailing mean (Figure 4) removes the seasonal cycle and shows the level directly: about 22,000 incidents per month until early 2020, a steep fall to about 17,000 by early 2021, a plateau through 2021 and a recovery during 2022–2023 to about 21,500–22,000, followed by a slight decline in 2024. 

![Rolling means.](../../exports/figures/fig05_rolling_means.png)

*Figure 4. Monthly incidents with a 3-month centred and a 12-month trailing mean. The 12-month mean shows the level shift and the recovery without seasonal noise.*

Year-over-year change (Figure 5) dates the break precisely. From March 2020 every month is below the same month of 2019, reaching −38.4% in April 2020. From 2022 YoY change is positive almost every month, with a peak of +35.3% in January 2023, which reflects recovery from a low base rather than a new high. In 2024 YoY changes are small and mostly negative. Annually, totals fell 18.6% in 2020 and rose 14.5% in 2022 and 9.7% in 2023. Month-over-month change is dominated by the seasonal cycle and is therefore less informative (Appendix Figure A2).

![Year-over-year change.](../../exports/figures/fig06_yoy_change.png)

*Figure 5. Year-over-year change in monthly incidents. Blue bars are decreases, red bars increases. The largest fall is April 2020; the 2022–2023 increases are a rebound from the COVID low.*

**Table 3.** Period comparison (means per month; shares over all incidents in the period).

| Period | Months | Mean incidents per month | Change vs pre-COVID | Arrest share | Domestic share |
|---|---|---|---|---|---|
| Pre-COVID (2017–19) | 36 | 22,238 | – | 20.4% | 19.2% |
| COVID (2020–21) | 24 | 17,632 | −4,606 (−20.7%) | 14.4% | 22.3% |
| Post-COVID (2022–24) | 36 | 21,227 | −1,011 (−4.5%) | 12.6% | 18.3% |

## 3.3 Anomaly and event analysis

The standard deviation of the monthly deviations from the baseline in 2017–2019 is 542 incidents, so the threshold |z| > 3 corresponds to a deviation of about 1,600 incidents. Figure 6 shows that every month from March 2020 to August 2022 exceeds this threshold: 30 consecutive anomalous months. After August 2022 only three isolated months in 2023–2024 cross it, and only barely (|z| between 3.0 and 3.5). The anomaly is therefore not a single bad month but a sustained period lasting well beyond the formal COVID years.

![Observed versus expected and anomaly score.](../../exports/figures/fig08_anomaly_score.png)

*Figure 6. Top: observed monthly incidents against the expected value from the 2017–2019 same-month mean; red points are anomalous months. Bottom: anomaly score z with the ±3 threshold. The anomaly starts in March 2020 and lasts until August 2022.*

The deepest month is April 2020, with 12,982 incidents against an expected 21,328 (−39.1%, z = −15.4). Breaking this month down by crime group (Figure 7) shows that the fall was broad but uneven. Theft (−2,310 incidents, −48%), battery (−1,265, −32%) and narcotics (−967, −84%) account for more than half of the drop. Criminal trespass fell by 58% and burglary by 39%. Motor vehicle theft fell only 16%, and weapons violations were the only group above their baseline (+7%). The pattern fits the closure of shops and reduced street activity; the near disappearance of narcotics incidents is consistent with fewer proactive police stops.

![April 2020 breakdown.](../../exports/figures/fig09_anomaly_breakdown.png)

*Figure 7. Change by crime group in April 2020 compared with the April 2017–2019 average (percentage and absolute change). Almost every group fell; narcotics fell most in relative terms and theft most in absolute terms.*

## 3.4 Driver analysis

**Crime groups.** Figure 8 decomposes the change in mean monthly incidents between the periods. The COVID drop of 4,606 incidents per month was led by theft (−1,914, about 42% of the drop), battery (−709) and narcotics (−583), while weapons violations rose (+268). The recovery from COVID to post-COVID (+3,595) was led by theft (+1,381) and motor vehicle theft (+1,156). Comparing the post-COVID period directly with the pre-COVID period, the small net change of −1,011 hides large movements in opposite directions. Motor vehicle theft more than doubled (+1,170 per month, +139%), and weapons violations (+53%) and assault (+11%) increased. Narcotics (−60%), burglary (−32%), criminal trespass (−32%), battery (−12%) and theft (−10%) stayed below their pre-COVID levels.

![Crime group contributions.](../../exports/figures/fig11_crime_group_contributions.png)

*Figure 8. Contribution of each crime group to the change in mean monthly incidents between periods. The bars add up to the total shown in each panel title. Theft dominates the COVID drop; motor vehicle theft dominates the long-run increase.*

The heatmap in Figure 9 shows the timing of these changes year by year. Narcotics was at or above its baseline until 2019, then fell by 44% in 2020 and by 55–65% in each later year, without recovering. Weapons violations rose sharply in 2020 and stayed about 40–60% above the baseline. Motor vehicle theft was close to its baseline in 2020–2021 and then jumped to +112% in 2022 and +189% in 2023. This timing matches the wave of thefts of certain Kia and Hyundai models that spread in US cities from summer 2022, which local data show was especially strong in Chicago (USAFacts, 2023). The rise in motor vehicle theft is therefore associated with a specific post-pandemic development rather than with the pandemic period itself. The crime mix changed accordingly: motor vehicle theft rose from 3.8% of all incidents before COVID to 9.5% after, while narcotics fell from 5.0% to 2.1% (Appendix Figure A4).

![Crime group heatmap.](../../exports/figures/fig13_crime_group_heatmap.png)

*Figure 9. Mean monthly incidents per year by crime group, as a percentage of the group's 2017–2019 mean (values clipped at ±100%). Blue cells are below the baseline, red cells above it.*

**Districts.** Figure 10 applies the same decomposition to the 22 police districts. During COVID, the largest absolute falls were in district 1 (Central, −555 incidents per month, −43%) and district 18 (Near North, −498, −39%), the downtown districts where offices, shops and tourism were most affected. These two districts also recovered most strongly afterwards. In the long run the picture is different: districts 11 (Harrison, −26%) and 7 (Englewood, −24%) remain clearly below their pre-COVID levels, whereas districts 12 (Near West, +17%), 19 (Town Hall, +11%) and 2 (Wentworth, +11%) are above them (Appendix Figures A5 and A6).

![District contributions.](../../exports/figures/fig16_district_contributions.png)

*Figure 10. Contribution of each police district to the change in mean monthly incidents (districts `031` and `061` excluded). The COVID drop is concentrated downtown; the long-run decline is concentrated in districts 11 and 7.*

**Decomposition path.** Figures 11 and 12 follow the overall change down to districts. For the COVID drop, theft is the largest contributor, and within theft the decrease is concentrated in district 1 and district 18; battery and narcotics fell most in the west- and south-side districts such as 11 and 7. For the recovery, theft returns mainly in the central and north-side districts, while the increase in motor vehicle theft is spread across many districts (2, 8, 4, 6, 12 and others). The district × crime group view (Appendix Figure A6) confirms that the lasting decline in districts 11 and 7 is associated mainly with fewer narcotics and battery incidents, while growing districts gained mostly motor vehicle theft.

![Decomposition path, COVID drop.](../../exports/figures/fig19_decomposition_pre_to_covid.png)

*Figure 11. Decomposition path of the COVID drop: overall change → crime groups (orange = expanded) → top six districts for each expanded group.*

![Decomposition path, recovery.](../../exports/figures/fig20_decomposition_covid_to_post.png)

*Figure 12. Decomposition path of the recovery from COVID to post-COVID. Theft returns downtown; motor vehicle theft rises across the city.*

**Arrest and domestic shares.** The arrest share fell from 20.4% before COVID to 14.4% during COVID and 12.6% after it (Figure 13). Holding each crime group's pre-COVID arrest rate fixed, the post-COVID crime mix alone would give an arrest share of 17.7%. About a third of the fall (−2.6 percentage points) is therefore associated with the changed mix, mainly fewer narcotics incidents, which almost always lead to an arrest, and more motor vehicle thefts, which rarely do. The remaining −5.1 points come from lower arrest rates within the same crime groups (Appendix Figure A7). The domestic share rose from 19.2% to 22.3% during COVID, when households spent more time at home, and returned to 18.3% afterwards. In line with this, incidents in apartments increased during COVID while street, sidewalk, restaurant and shop locations decreased (Appendix Figure A8).

![Arrest and domestic shares.](../../exports/figures/fig21_arrest_domestic_share.png)

*Figure 13. Monthly arrest share and domestic share; dashed lines are period values. The arrest share drops in 2020 and does not recover; the domestic share peaks during COVID and then returns to its earlier level.*

## 3.5 Robustness

The anomaly result does not depend on the threshold. Thresholds of 2.5 and 3 flag the same COVID months (34 and 33 months in total, 22 of them in 2020–2021); a threshold of 2 adds only a few months in 2017–2019. The STL-remainder rule flags only April 2020 (Figure 14, right), because STL absorbs the lasting level shift into its trend: it detects the sudden shock, whereas the baseline rule detects the sustained change. Rolling windows of 6, 12 and 24 months all show the same fall and recovery, differing only in timing and smoothness (Figure 14, left). Using incidents per day instead of per month gives almost identical period changes (−20.8% and −4.6% instead of −20.7% and −4.5%).

![Robustness of the time-series results.](../../exports/figures/fig10_robustness.png)

*Figure 14. Left: 6-, 12- and 24-month trailing means. Right: anomaly score from the baseline rule and from the STL remainder, with the ±3 threshold.*

The driver ranking is also stable. Contributions computed from the single years 2019 → 2021 and 2019 → 2024 rank the crime groups almost exactly as the period means do (Spearman ρ = 0.91 and 0.90, Figure 15). Motor vehicle theft remains the largest increase and narcotics the largest long-run decrease in both versions.

![Driver robustness.](../../exports/figures/fig24_driver_robustness.png)

*Figure 15. Crime-group contributions based on period means (x-axis) versus single years (y-axis). Points close to the diagonal indicate the same result with both definitions.*

# 4. Discussion

The results show a fall of about a fifth in 2020–2021 that lasted, as a sustained anomaly, until mid-2022, followed by a recovery to a level still 4.5% below the pre-COVID mean but with a different composition of offences and a different geography.

These patterns are consistent with routine activity theory (Cohen & Felson, 1979). Fewer people in shops, offices and public transport plausibly reduced opportunities for theft downtown, and more time at home is consistent with the temporary rise in the domestic share and in incidents in apartments. The results also agree with earlier studies that found large but uneven falls in spring 2020 across US cities (Ashby, 2020; Abrams, 2021) and strong variation between crime types and communities in Chicago (Campedelli et al., 2020). This study adds the later years, which show a changed post-pandemic structure.

These interpretations describe **associations**, not causes. Several alternative explanations cannot be separated with these data. The dataset records *reported* crime, so changes in reporting behaviour and in police activity affect the counts. Offences such as narcotics and weapons violations are largely discovered by proactive policing, so their decline or rise may reflect enforcement priorities as much as offending. Other events overlap with the COVID period, including the protests and unrest of mid-2020, changes in police staffing, and the vehicle-theft trend of 2022–2023, which was linked to vulnerable car models rather than to the pandemic. The arrest-share decline is partly a crime-mix effect, which shows how an aggregate indicator can move without any change in the underlying process.

The two parts of the analysis complement each other. The time-series analysis shows *when* the change happened and how unusual it was, but not *what* changed; the driver analysis shows which crime groups and districts account for it, but contributions add up arithmetically, so they locate the change without testing why. A useful extension would be a model that includes population, mobility (for example public-transport ridership) and police staffing, which would allow some of the alternative explanations to be tested.

**Data quality and aggregation choices.** The data were complete at the monthly level and most corrections affected few records. The large location-label change in 2019–2020 and the shift between `RESIDENCE` and `APARTMENT` show that categorical breakdowns can change because of recording practice, so locations were used only as supporting evidence. The monthly grain removes the estimated-date artefact but hides events lasting days or weeks. Whole calendar years make the periods simple and reproducible, but the anomaly analysis shows that the change lasted until mid-2022, so a data-driven boundary would end the COVID period later. Counts were used instead of rates because population data were not part of the study; district-level rates would be needed to compare crime intensity between districts. Finally, recent records may still be reclassified, so future extracts may differ slightly.

**Data virtualization and BI reflection.** In this project all transformations run in Python notebooks on downloaded files, which is reproducible but duplicates logic. In a data-virtualization architecture the label harmonisation (district padding, crime-type and location mappings) would belong in the **virtualized/federated layer** as a view over the portal API, so that every consumer sees the same cleaned categories without copying the data. The derived metrics (monthly incidents, period means, YoY change, arrest share, anomaly score) would belong in the **semantic model**, defined once with their denominators, while the report layer would contain only visual choices such as colours and rolling-window selectors. The benefit is **consistency**: the arrest share, for example, has one definition instead of one per notebook or dashboard. The main governance consideration is **lineage and versioning**: because the source is updated daily and records can be reclassified, the virtual layer should expose the extraction date and keep the mapping tables under version control, otherwise two reports built on the "same" view at different times could show different numbers without anyone knowing why. Privacy is a secondary concern: even block-level addresses should stay in the source layer and only aggregated counts should reach the semantic model.

# 5. Conclusion

Monthly reported crime in Chicago fell from 22,238 incidents per month in 2017–2019 to 17,632 in 2020–2021 (−20.7%) and recovered to 21,227 in 2022–2024, still 4.5% below the pre-COVID level. The three best-supported findings are:

1. The pandemic period corresponds to a sustained anomaly, not a short shock: every month from March 2020 to August 2022 was more than three standard deviations below its pre-COVID expectation, with the deepest point in April 2020 (−39%).
2. The COVID drop is associated mainly with theft, battery and narcotics and was concentrated in the downtown districts 1 and 18, which also recovered most.
3. After the pandemic, the total returned close to its earlier level but with a different composition: motor vehicle theft more than doubled and weapons violations rose by half, while narcotics, burglary and criminal trespass remained far lower; districts 11 and 7 remain about a quarter below their pre-COVID level.

The practical implication is that a single citywide count is not enough to monitor post-pandemic crime: dashboards should track crime groups and districts against their own seasonal baselines, because opposite movements cancel out in the total. The natural next step is to add population, mobility and policing data to test which of the associations found here persist once these factors are taken into account.

# References

Abrams, D. S. (2021). COVID and crime: An early empirical look. *Journal of Public Economics, 194*, 104344. https://doi.org/10.1016/j.jpubeco.2020.104344

Ashby, M. P. J. (2020). Initial evidence on the relationship between the coronavirus pandemic and crime in the United States. *Crime Science, 9*, 6. https://doi.org/10.1186/s40163-020-00117-6

Campedelli, G. M., Favarin, S., Aziani, A., & Piquero, A. R. (2020). Disentangling community-level changes in crime trends during the COVID-19 pandemic in Chicago. *Crime Science, 9*, 21. https://doi.org/10.1186/s40163-020-00131-8

City of Chicago. (2026). *Crimes – 2001 to Present* [Data set]. Chicago Data Portal. https://data.cityofchicago.org/Public-Safety/Crimes-2001-to-Present/ijzp-q8t2 (accessed 15 December 2026)

Cleveland, R. B., Cleveland, W. S., McRae, J. E., & Terpenning, I. (1990). STL: A seasonal-trend decomposition procedure based on loess. *Journal of Official Statistics, 6*(1), 3–73.

Cohen, L. E., & Felson, M. (1979). Social change and crime rate trends: A routine activity approach. *American Sociological Review, 44*(4), 588–608.

USAFacts. (2023). *Car thefts are on the rise: Which cities have seen the biggest increases?* https://usafacts.org/articles/car-thefts/

# AI-assistance statement

[To be completed by the student according to the university's policy on AI-assisted work, as required by the assignment brief.]

# Appendix: additional figures

All figures are produced by the notebooks in `notebooks/` and saved in `exports/figures/`.

![Yearly totals.](../../exports/figures/fig02_yearly_totals.png)

*Figure A1. Reported incidents per year, coloured by period.*

![Month-over-month change.](../../exports/figures/fig07_mom_change.png)

*Figure A2. Month-over-month change, dominated by the seasonal cycle.*

![Relative change by crime group.](../../exports/figures/fig12_crime_group_relative_change.png)

*Figure A3. Relative change by crime group, COVID and post-COVID compared with pre-COVID.*

![Crime mix shares.](../../exports/figures/fig15_crime_mix_shares.png)

*Figure A4. Share of each crime group in all incidents, by period.*

![District heatmap.](../../exports/figures/fig17_district_heatmap.png)

*Figure A5. Mean monthly incidents per year by district, as a percentage of the 2017–2019 mean.*

![District by crime group.](../../exports/figures/fig18_district_by_crime_group.png)

*Figure A6. Change in mean monthly incidents by district and crime group, pre- to post-COVID.*

![Arrest share by crime group.](../../exports/figures/fig22_arrest_share_by_group.png)

*Figure A7. Arrest share by crime group and period.*

![Location changes.](../../exports/figures/fig23_location_changes.png)

*Figure A8. The 12 locations with the largest change in mean monthly incidents.*

![Small multiples by crime group.](../../exports/figures/fig14_crime_group_small_multiples.png)

*Figure A9. 12-month rolling mean of each crime group, indexed to its pre-COVID mean (= 100).*

![Day-of-month artefact.](../../exports/figures/dataC2_day_of_month.png)

*Figure A10. Mean daily incidents by day of month; the 1st of each month is inflated by estimated dates.*

![Location label switch.](../../exports/figures/dataB4_location_label_switch.png)

*Figure A11. Records in the 35 paired location labels by old and new spelling, by year.*

![Non-standard district codes.](../../exports/figures/dataB2_nonstandard_districts.png)

*Figure A12. Records with a non-standard district code, by year.*
