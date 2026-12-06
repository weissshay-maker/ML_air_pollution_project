# Estimating High Pollution Days at Unmonitored Locations

## Executive summary

A local authority can use this project's estimates as one source of information when considering where further air-quality monitoring may be useful. The model estimates how many days had high PM2.5 pollution at a location, using measurements from other stations on the same days. In a test at 10 stations, its estimates differed from the observed counts by an average of **20.52 days**, compared with **23.55 days** for a simple estimate based on the average high-pollution rate in the training data. The improvement was smaller than the project's target and is uncertain because the test included only 10 stations. The results should support further investigation, not determine where to install a station on their own.

## The problem

Air pollution can vary between locations, but permanent monitoring stations cannot be placed everywhere. A local authority may need to identify areas where more information about air quality would be useful.

This project asks whether measurements from existing stations can help estimate the number of high-pollution days at another location. The estimate describes a period for which measurements from the existing stations are already available. It does not predict tomorrow's air quality.

A day is considered a high-pollution day in this project when its average PM2.5 level is **above 25 micrograms per cubic metre**. PM2.5 consists of very small particles in the air. This project uses that level to define its outcome. It does not use the model to determine legal compliance.

## Data

The analysis uses half-hourly PM2.5 measurements from **2012 to 2019**. The measurements came from a [Technion research dataset](https://github.com/TCEEH/wkNNrImputation), and station locations came from a [government station list](https://data.gov.il/he/datasets/ministry_of_the_environment/air-stations). The station matches and historical locations were reviewed.

The analysis used 50 matched stations. Of these, 30 supplied the data used to train the model, 10 were used to compare and choose models, and 10 were used for the final test.

A daily average was calculated only when at least **36 of the 48** half-hour readings were available. This was a project rule for data completeness.

## How the estimate works

For each day and location, the model considers the location, the time of year, and pollution measurements from up to three nearby stations in the training network. It estimates the chance that the location had a high-pollution day.

Adding these daily chances gives the expected number of high-pollution days over the days that could be estimated. For example, two days with a 50% estimated chance each contribute one expected high-pollution day together.

The model needs a usable reading from at least one training-network station for a day to be estimated. If some days cannot be estimated, the result covers only the days with predictions. It should not be presented as a complete annual count.

## Results

To test the model, we compared its estimates with measurements from 10 stations that did not supply its nearby-station readings. For each station and year, we compared the estimated and observed counts on the same days. We then gave each station equal weight in the overall result.

The model's average error was **20.52 days**. A simple estimate based on the training data's overall high-pollution rate had an average error of **23.55 days**. The model therefore reduced the error by **3.03 days**, or **12.9%**.

This is a modest improvement. The project's provisional target was a 20% reduction, which was not met. The test also included only 10 stations. Because results varied between stations, the data do not establish that the model would improve on the simple estimate at every new location.

The test covered **19013 days** across the 10 stations. Some station-years had much less data than a full year, so the results describe the days included in the comparison.

## Where the model made errors

Errors differed substantially between stations. In the final test, the average error at individual stations ranged from about **1 day to 53 days**.

The development analysis also found a large error at ASHALIM in 2017. On 318 days with both a usable measurement and a prediction, the station recorded **259 high-pollution days**, while the model estimated about **74**. The reason for this difference is unknown. It shows that the model can miss important local conditions and should not be relied on without further checks.

## Limitations

The measurements cover **2012 to 2019**. They do not establish how well the model describes current conditions or predicts future years.

The model uses measurements from other stations on the same day. It is therefore unsuitable for advance warnings or decisions that must be made before those measurements exist.

Existing monitoring stations may not represent all unmonitored locations. Local pollution sources or conditions may also affect a location in ways that nearby measurements do not capture.

Finally, the estimates can cover fewer than all days in a year. The number of days included must always be shown with the estimated count.

## Recommendation

Use the estimates to **support a preliminary review** of places where additional measurements may be useful. Consider them alongside local knowledge, population exposure, existing monitoring, and practical constraints.

Before using the model to make a monitoring decision, collect or review more recent measurements and agree on how locations will be compared. The current results do not establish a cutoff for choosing a location or show that the model can replace direct monitoring.

## Model card

**Purpose:** Estimate the expected number of high-PM2.5 days at a location using measurements from existing stations for the same period.

**Data used:** Half-hourly PM2.5 readings from 2012 to 2019, station locations, and time of year. Data from 50 stations were used: 30 for training, 10 for validation, and 10 for testing.

**What it returns:** An expected count for days with enough nearby monitoring data, together with the numbers of days included and missing.

**Performance:** On the final test at 10 stations, the model's estimated count differed from the observed count by an average of **20.52 days** over the days included in the comparison. This was **12.9% better** than the simple estimate based on the overall rate of high-pollution days in the training data, which had an average error of 23.55 days. The model also had a lower average error than an estimate based on the nearest station, at 24.61 days, and a linear model, at 22.55 days.

On the 10 validation stations, the model's average error was **21.64 days**, a **19.4% improvement** over the simple estimate. The final test provides the main result because the validation stations were used to help choose the model.

Performance varied between locations, and the test included only 10 stations. The improvement is therefore uncertain and may not apply to every new location. The project's provisional target of a 20% improvement was not met on the final test.

**Do not use for:** Forecasting future pollution, issuing health alerts, deciding legal compliance, or making a monitoring decision without further evidence.

**Main risk:** A location can have pollution patterns that nearby stations do not capture, leading to a large error.

**Data sources:** [Technion measurements](https://github.com/TCEEH/wkNNrImputation) and the [government station list](https://data.gov.il/he/datasets/ministry_of_the_environment/air-stations).
