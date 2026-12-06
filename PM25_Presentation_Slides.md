# Presentation: Estimating High Pollution Days

A 10-minute presentation for managers and engineers. Each numbered section is one slide. Speaker notes are suggestions and are not part of the slide text.

---

## Slide 1 — Estimating high pollution days at new locations

**Using existing air-quality stations to support monitoring decisions**

Historical PM2.5 data from 2012 to 2019

### Speaker notes — 45 seconds

Permanent stations cannot cover every location. We examined whether measurements from existing stations could help estimate how many days had high pollution at another location. The intended use is to support a preliminary review of locations that may need further monitoring.

---

## Slide 2 — The decision and the question

**Decision:** Where might more air-quality monitoring be useful?

**Question:** How many days had high PM2.5 at a location without a station?

A high-pollution day means a daily average **above 25 µg/m³**.

The estimate uses readings from the same day, after those readings are available.

### Speaker notes — 1 minute

PM2.5 refers to very small particles in the air. We use 25 µg/m³ as the project's definition of a high-pollution day. This is a retrospective estimate. It cannot tell us tomorrow's air quality or provide an advance warning. It is one input to a monitoring decision, not a decision rule on its own.

---

## Slide 3 — Data and station split

**50 matched stations** with measurements from **2012 to 2019**

- **30 stations** to train the models and provide neighboring readings
- **10 stations** to compare and choose models
- **10 stations** for the final evaluation

A daily average needs at least **36 of 48** half-hour readings.

### Speaker notes — 1 minute

The measurements came from a Technion research dataset. Station locations came from the government station inventory. The station names and historical locations were reviewed. We split by station because our main question is about new locations. The instructor approved this design. This evaluates new locations in the same historical period, not future years. The 36-reading rule is our project rule, not a verified regulatory requirement.

Sources: https://github.com/TCEEH/wkNNrImputation and https://data.gov.il/he/datasets/ministry_of_the_environment/air-stations

---

## Slide 4 — How the estimate works

**Each day:** use location, time of year and readings from up to three nearby training stations.

**Each year:** add the daily chances of high pollution.

Two days with a 50% chance each contribute **one expected high-pollution day**.

The result also reports how many days had enough data to estimate.

### Speaker notes — 1 minute 15 seconds

The model estimates a probability for each day. We add those probabilities to obtain an expected count. We do not count days using a yes-or-no probability threshold. A day needs an eligible reading from at least one training station. If some days cannot be estimated, the count covers only the predictable days. It is a complete annual count only when every day is predictable. A training station cannot use its own reading as a neighbor.

---

## Slide 5 — Comparing the models

We compared several approaches using station-based training and validation.

The selected **Random Forest** had a validation error of **21.64 days**.

A simple estimate based on the training data had an error of **26.86 days**.

The selected model reduced validation error by **19.4%**.

### Speaker notes — 1 minute

We compared the selected forest with simple estimates and other models. Errors compare estimated and observed high-day counts over the same days. We first average errors across years for each station, then give each station equal weight. The forest's validation advantage over the untuned boosting model was small: 21.64 versus 21.88 days. A separate adjustment intended to improve probabilities made validation results worse, so we kept the original forest.

---

## Slide 6 — Final test results

**Average count error on 10 test stations**

| Approach | Error in days |
|---|---:|
| Selected Random Forest | **20.52** |
| Linear model | 22.55 |
| Training-data average | 23.55 |
| Nearest-station rule | 24.61 |

The forest reduced error by **12.9%** compared with the training-data average.

### Speaker notes — 1 minute 30 seconds

Lower error is better. The forest reduced the error by 3.03 days compared with the simple training-rate estimate. The project's provisional target was a 20% improvement, so it was not met. The test covered 19013 days across 63 station-years. Some years had less than a full year's data, so these are covered-day comparisons. Only 10 test stations were available. The uncertainty range for the improvement includes no improvement, so the result should not be treated as a guaranteed gain at new locations.

---

## Slide 7 — Errors differed by location

On the final test, average station errors ranged from about **1 to 53 days**.

At **ASHALIM in 2017**, a development example:

- **259** observed high-pollution days
- About **74** expected high-pollution days
- **318** days included in the comparison

### Speaker notes — 1 minute

This example shows why an average can hide a large local error. The cause of the ASHALIM difference is unknown. We did not remove the year or assume that its measurements were wrong. ASHALIM is a development example, not one of the final test stations. The model may miss conditions that nearby stations do not capture.

---

## Slide 8 — What the model can and cannot support

**Can support** a preliminary review of locations that may need more measurements.

**Cannot support** advance pollution warnings or a conclusion about legal compliance.

Results describe **2012 to 2019** and depend on available station readings.

### Speaker notes — 1 minute

The model uses other stations' same-day readings, so its intended use is retrospective. It does not establish performance in current or future conditions. Unmonitored communities may differ from existing station locations. Predictions can also be missing when the network has insufficient readings. Results should always show how many days were included.

---

## Slide 9 — Recommendation

Use the estimates alongside **local knowledge** and **additional measurements**.

Before choosing a location, agree on selection criteria and review more recent data.

**The model is a starting point for investigation.**

### Speaker notes — 30 seconds

The model offers a modest improvement in this test, but errors can be large. It can help direct questions and further measurement. It should not independently determine where a permanent station is installed. Thank you. We welcome your questions.

---

## Questions to prepare for

- Why split by station instead of by year? The intended use is estimating historical pollution at a new location using the same day's existing station readings. The instructor approved the location-based design. It does not test future-year forecasting.
- Is the improvement certain? No. The test included 10 stations and its uncertainty range includes no improvement.
- Why sum probabilities? Their sum gives the expected number of high days over the days with predictions. A daily yes-or-no threshold is not needed for this count.
- What happened after final testing? Two additional experiments reused the test stations for exploration. They did not change the frozen final model and are not a new independent test.
- What about the earlier split? After adding station matches, the split was regenerated. The author states that the earlier results were discarded, did not influence retained decisions, and the analysis was rerun. It is not established whether current test stations were previously inspected.
