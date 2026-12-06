# Presentation: Estimating High Pollution Days

Each numbered section is one slide. Speaker notes are suggestions and are not part of the slide text.

---

## Slide 1 — Estimating high pollution days at new locations

**Using existing air-quality stations to support monitoring decisions**

Historical PM2.5 data from 2012 to 2019

### Speaker notes — 45 seconds

Permanent stations cannot cover every location. We examined whether measurements from existing stations could help estimate how many days had high pollution at another location. The intended use is to support a preliminary review of locations that may need further monitoring.

---

## Slide 2 — Recommendation: strengthen air-quality monitoring

We need to add more monitoring stations in Israel, and choosing where additional stations should be placed is important.

- **17.7%** of eligible training station-days exceeded 25 µg/m³. This shows that it is crucial for public health in Israel to have good air quality monitoring.
- Some locations are far from the available training-network stations. This shows that some areas don't have good coverage.
- **30.2%** of training-network half-hour readings were missing in the historical data. This shows that current data is of poor quality.



### Speaker notes — 45 seconds

The historical training data show frequent high-pollution days and missing readings. The missing share includes periods when stations may not have been operating. Some locations were far from the nearest available training station. These findings support reviewing where more monitoring could help, alongside current station locations, local conditions, and costs. This study does not measure how many geographic areas lack coverage or establish where new stations should be placed. More stations could provide more nearby measurements and help the model, but we have not tested a larger network, so improvement is not guaranteed.

---

## Slide 3 — The decision and the question

**Decision needed to be made:** Where might more air-quality monitoring be useful?

**Question:** How many days had high PM2.5 at a location without a station?

A high-pollution day means a daily average **above 25 µg/m³**.

Data includes: retrospect same day readings from air quality monitoring stations.

### Speaker notes — 1 minute

PM2.5 refers to very small particles in the air. We use 25 µg/m³ as the project's definition of a high-pollution day. This is a retrospective estimate. It cannot tell us tomorrow's air quality or provide an advance warning. It is one input to a monitoring decision, not a decision rule on its own.

---

## Slide 4 — Data and station split

Each observation is a day at an existing station. We use a station's daily PM2.5 average only if at least **36 of 48** half-hour readings are available. 

Target column is_high_pollution_day: 1 if the daily average is greater than 25 µg/m³, and 0 otherwise.

**50 stations** with measurements from **2012 to 2019**

- **30 stations** to train the models and provide neighboring readings
- **10 stations** to compare and choose models
- **10 stations** for the final evaluation

**Why split by station?** To test estimates at locations not used for training.

### Speaker notes — 1 minute

The measurements came from a Technion research dataset. Station locations came from the government station inventory. The station names and historical locations were reviewed. We split by station because our main question is about new locations. The instructor approved this design. This evaluates new locations in the same historical period, not future years. The 36-reading rule is our project rule, not a verified regulatory requirement.

Sources: https://github.com/TCEEH/wkNNrImputation and https://data.gov.il/he/datasets/ministry_of_the_environment/air-stations

---

## Slide 5 — How the estimate works

**Each day:** use location, time of year and readings from up to three nearby training stations. We use a nearest station baseline.

**Each year:** We sum up the daily chances of high pollution.

**Expected high-pollution days = sum of daily probabilities for days with predictions.**

The result also reports how many days were actually included.

### Speaker notes — 1 minute 15 seconds

The model estimates a probability for each day. We add those probabilities to obtain an expected count. We do not count days using a yes-or-no probability threshold. A day needs an eligible reading from at least one training station. If some days cannot be estimated, the count covers only the predictable days. It is a complete annual count only when every day is predictable. A training station cannot use its own reading as a neighbor.

---

## Slide 6 — Success criterion

**Main metric: equal-station mean absolute error (MAE), in days.**

For each station and year, calculate the absolute difference between the predicted and observed high-day counts on the same covered days. Average these errors across years within each station, then average across stations equally.

**Project target:** Reduce error by at least **20%** compared with the training-data average.

**Validation:** 21.64 days versus 26.86 days. Improvement: **19.4%**. The model did not meet our Success criterion!

**Limit:** This measures count accuracy. We did not test whether the model ranks locations correctly for new stations.

### Speaker notes — 1 minute

For each station and year, we compare the expected and observed high-day counts on the same days. We average the absolute errors across years within each station, then average the stations equally. Incomplete years are not converted to full-year estimates. The 20% target was a provisional project goal, not a separate course requirement. The validation improvement was 19.4%, so it did not reach the target. Count error does not show whether the model orders locations correctly when choosing where to investigate. That would need a separate evaluation, together with agreed selection criteria. The final test result follows.

---

## Slide 7 — Comparing the three model families

**Validation count MAE across 10 stations**

| Model | MAE |
|---|---:|
| Random Forest, CV selected | **21.64 days** |
| Gradient boosting, untuned | 21.88 days |
| Gradient boosting, CV selected | 22.47 days |
| Logistic regression, CV selected | 24.10 days |

The selected Random Forest was **0.24 days** ahead of untuned gradient boosting on validation.

### Speaker notes — 1 minute

We compared three model families using the same station-aware training folds and external validation stations. Each CV-selected model uses settings chosen on the training stations. We also retained the untuned gradient boosting result because it was close to the selected forest. The difference was small, so we should not claim a clear general advantage. The next slide shows the final test comparison against the baselines.

---

## Slide 8 — Final test: the model comparison ladder

**Average count error on the same covered days at 10 test stations.**

| Approach | How it estimates high-pollution days | Error |
|---|---|---:|
| Prior | Uses the training data's overall high-day rate | 23.55 days |
| Rule | Uses the nearest eligible station's daily high or low result | 24.61 days |
| Linear model | Combines location, season and nearby readings | 22.55 days |
| Random Forest | Combines the same inputs using many decision trees | **20.52 days** |

The forest improved on the prior by **12.9%**, below the **20%** project target.

### Speaker notes — 1 minute 30 seconds

This is the final comparison after the forest was selected using training and validation data. The prior applies the training high-day rate to the covered days. The nearest-station rule uses whether the closest eligible training station was above the cutoff on each day. The linear model is regularized. The forest reduced average error by 3.03 days compared with the prior, but the provisional 20% goal was not met. The test covered 19013 days across 63 station-years. Some years were incomplete. Only 10 stations were tested, and the uncertainty range for the improvement includes no improvement.

---

## Slide 9 — Where the model makes large errors

**Final test:** average error ranged from about **1 to 53 days** across stations.

The largest station average was **52.92 days** at TAHANA_MERKAZIT, across 2 covered years.

**Development example:** ASHALIM in 2017 had **259 observed** high days versus about **74 expected**, on 318 covered days.

In validation, the model missed **78.3%** of observed July high days at the diagnostic 0.5 cutoff.

### Speaker notes — 1 minute

Error analysis: distance, seasonality, and ASHALIM. The model can underestimate or overestimate the number of high days, and the average across stations hides large differences. TAHANA_MERKAZIT had the largest average count error in the final test, but only 2 covered years were available there. ASHALIM is a development example, not a test station. Its 2017 error was a large underestimate. On those covered days, ASHALIM had an average PM2.5 of 42.50 µg/m³ while the nearest available stations averaged 18.30. The neighbor readings did not capture the same increase, but the reason is unknown. The July missed-day rate uses 0.5 only as a diagnostic cutoff, not for the yearly count. We did not remove the year or assume the measurements were wrong. These station examples do not establish which populations or communities will experience worse performance.

---

## Slide 10 — Explaining what influenced the model overall

**SHAP** describes how each input changes the model's predicted chance of a high-pollution day.

Across **15285 validation days**, readings from the three nearest available training stations had the largest average influence.

This is consistent with a shared pollution signal. It does not prove the model learned the cause or rule out shortcuts.

### Speaker notes — 45 seconds

We used SHAP to explain the selected forest's predicted probabilities. We first averaged the size of each input's contribution within each station, then gave stations equal weight. Higher neighboring readings generally increased the predicted chance. Season, location and distance had smaller average effects, although their effects varied by case. Inputs can be related, so SHAP can share credit between them. Location may also reflect station-specific patterns. These explanations describe the model and do not prove why pollution occurs or that every feature is safe from shortcuts.

---

## Slide 11 — Three individual explanations

- **HAYOVEL:** high nearby readings helped predict a high day correctly. Predicted chance: **99.75%**.
- **ASHALIM:** low nearby readings helped produce a **2.07%** chance, but the observed day was high.
- **BAR_ILAN:** high nearby readings produced a **98.91%** chance, but the observed value was just below the cutoff.

### Speaker notes — 45 seconds

These are three selected illustrations, not a representative sample. At HAYOVEL on 23 May 2019, all three nearby readings were high and the observed day was high. At ASHALIM on 21 May 2017, low nearby readings lowered the predicted chance even though the target was 35.45 µg/m³. On 9 February 2012 at BAR_ILAN, nearby readings were high but the observed target was 24.03 µg/m³, just below 25. The examples show both useful shared signals and cases where nearby measurements do not match the target location.

---

## Slide 12 — Anomaly-score experiment

We used **Isolation Forest** to identify unusual inputs compared with training data.

On validation, the most unusual group had greater probability error than the least unusual group. The groups also differed in their high-day rates and stations.

**Extra experiment:** adding the unusualness score changed validation count error from **21.64 to 21.56 days**. This did not establish an improvement.

### Speaker notes — 50 seconds

The detector learned from the training inputs without using pollution labels. It was a diagnostic, not a way to declare a measurement wrong or remove it. The probability error was 0.1213 in the most unusual validation group versus 0.0788 in the least unusual group, but the groups had different class balance and station composition. We later tested the score as an extra input, fitting the detector and classifier inside each training fold. Training-station out-of-fold count error changed from 22.14 to 22.46 days. On validation the change was only 0.08 days in favor of adding the score, and the uncertainty interval included no improvement. We kept the frozen original model. Unusual observations are not automatically errors.

---

## Slide 13 — Geographic clustering experiment

We grouped stations by location to compare errors in geographically close areas.

Two groups were selected using the **30 training station coordinates**.

On validation, average count error was **22.27 days** for 7 stations and **20.19 days** for 3 stations.

The groups were small and differed in coverage. They did not establish a reliable geographic pattern.

### Speaker notes — 45 seconds

We compared two to six groups using only the training station coordinates and selected two groups based on how clearly the locations were separated. The group definitions did not use pollution outcomes. We then assigned validation stations to the groups and compared their errors. Different station conditions, coverage and small groups limit the comparison. This was a descriptive analysis of model errors, not a model feature experiment. The clusters were not added to the final predictor, and the analysis did not establish where the model would be reliable for new locations.

---

## Slide 14 — What the model can and cannot support

**Can support** a preliminary review of locations that may need more measurements.

**Cannot support** advance pollution warnings or a conclusion about legal compliance.

Results describe **2012 to 2019** and depend on available station readings.

### Speaker notes — 1 minute

The model uses other stations' same-day readings, so its intended use is retrospective. It does not establish performance in current or future conditions. Unmonitored communities may differ from existing station locations. Predictions can also be missing when the network has insufficient readings. Results should always show how many days were included.

---

## Slide 15 — Recommendation

Use the estimates on a specific location alongside local knowledge and additional measurements.

**The model is a starting point for investigation.** possible future work can include: adding quarterly count MAE as a secondary metric, Examine the Israeli daily PM2.5 value of 37.5 µg/m³, investigate pollution sources, adding more features such as other pollutants and weather conditions.

### Speaker notes — 30 seconds

The model offers a modest improvement in this test, but errors can be large. It can help direct questions and further measurement. It should not independently determine where a permanent station is installed. Thank you. We welcome your questions.

---

## Questions to prepare for

- Why split by station instead of by year? The intended use is estimating historical pollution at a new location using the same day's existing station readings. The instructor approved the location-based design. It does not test future-year forecasting.
- Is the improvement certain? No. The test included 10 stations and its uncertainty range includes no improvement.
- Why sum probabilities? Their sum gives the expected number of high days over the days with predictions. A daily yes-or-no threshold is not needed for this count.
- Does a lower count error mean the model can choose where to install a station? Not by itself. We did not test how well it ranks locations, and selection criteria have not been agreed.
