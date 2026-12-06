# ML final project: session handoff

Updated: 2026-12-06, Asia/Jerusalem.

## Resume here

The active project is `/Users/michaeldimenshtein/Documents/ML_final_project`. IDE tabs can still refer to the older copy under `DataScienceCourse/ML/ML_Project`. Do not edit that older copy by mistake.

**Next: item 10, finish the repository.** The user agreed to this plan:

1. Update `README.md` to reflect the final model, test results, and the user's confirmation that the data reuse terms are acceptable.
2. Add the required short AI-use statement.
3. Make the model, inference code, and relevant MLflow results accessible to a reviewer.
4. Review the repository for outdated statements and missing files.

After that, prepare the report and slides, then complete a fresh full run and submission checks. Measure whether the full run meets the course's 30-minute limit. Do not claim that the final project has passed that check yet.

The user confirmed that they checked the data reuse terms and that they are all good. Record this as the user's confirmation. Do not invent license names, redistribution permissions, or legal details that were not provided. Raw files are still ignored by Git. Decide how reviewers access them during repository completion.

## Current status

- Items 1–5: completed data setup, baselines, tuning, calibration, and error analysis.
- Item 6: completed global SHAP and three individual explanations.
- Item 7: completed required unsupervised Isolation Forest analysis. Two further exploratory experiments were added later.
- Item 8: the Random Forest was frozen and evaluated on the 10 test stations. The test results are saved in the notebook.
- Item 9: the final predictor was saved and reloaded. Raw-input inference reproduced the exported validation predictions. Final repository and fresh-environment checks remain.
- Item 10: partly done. The README still has outdated text, no short AI-use statement, and the ignored MLflow database is not directly accessible to reviewers.
- Item 11: report and slides pending. The course report is up to 6 pages, including an executive summary and model card. The presentation is 10 minutes, followed by 5 minutes of questions.
- Item 12: final full run, packaging, and submission checks pending. Commit or push only when requested.

Read the current `/Users/michaeldimenshtein/Documents/DataScienceCourse/AGENTS.md`. The user explicitly applies it to this project. Keep explanations concise and in simple English. Preserve user edits and outputs. Do not invent results or sources. Ask about unresolved assignment or data ambiguities before dependent work. Do not change the frozen model without a new request.

## Agreed decision and data setup

- The intended result is an **expected number of high-pollution days in a calendar year at a new X/Y location**. This is retrospective, using other stations' same-day measurements. It is not a forecast before the day's measurements are available.
- The target is `is_high_pollution_day`: 1 when `daily_pm25_avg` is strictly greater than **25 µg/m³**, otherwise 0.
- Use fixed UTC+2 all year, including summer. Do not silently change to daylight-saving-aware day boundaries.
- Require at least **36 of 48** half-hour readings for an eligible target or neighbor daily mean. This is the agreed project rule, not a verified regulatory completeness claim.
- The 50 matched stations are split with seed 42 into **30 training, 10 validation, and 10 test stations**. The instructor approved the evaluation design. The user confirmed the station matches and historical coordinates were reviewed.
- Only training stations supply neighbor measurements. A training target station cannot supply its own reading. Validation and test readings never supply neighbor predictors.
- The old split was regenerated. The user explicitly says the old split's results were discarded, did not influence decisions retained in this project, and the analysis was rerun from the beginning. The user asked to keep a disclosure including that clarification and Codex's recommendation. The notebook has that disclosure. Avoid claiming the current test stations were never previously inspected, because that has not been established.

The main metric is **equal-station covered-day count MAE**. Sum daily probabilities within each station-year on days with both a valid observed target and a prediction. Compare with observed high days on the same days. Average absolute errors over years within each station, then average stations equally. Do not annualize incomplete years.

For a new location, sum probabilities over days with at least one eligible training-network neighbor. Return the expected count, predictable-day count, and missing-day count. If no days are predictable, return a missing expected count. Label the result as a full-year count only if all days are predictable. The user agreed to this rule.

No daily yes/no alert is required. The **0.5 probability threshold** is a conventional diagnostic used for confusion matrices and case descriptions, not the yearly count calculation or an operational alert threshold. Course slides mention choosing a threshold from cost or budget on validation. If needed, explain that this project sums probabilities for counts, and consider confirming the interpretation with the instructor rather than inventing an alert decision.

The provisional project success target is a 20% reduction in equal-station MAE versus training prevalence. It is not a separate course requirement.

## Final model and results

The frozen model is the **CV-selected Random Forest without sigmoid adjustment**, fitted on the 30 training stations. It has 100 trees, `max_depth=10`, `min_samples_leaf=5`, `random_state=42`, and median imputation in the fitted pipeline. Other settings use the pinned scikit-learn defaults. `tuned_models["Random Forest"]` is the selected model. `models["Random Forest"]` is the earlier untuned baseline. `sigmoid_forest_pipeline` is the tested but rejected adjustment.

The 10 numeric predictors are X/Y in km, sine and cosine seasonal encoding, and PM2.5 and distance for each of the three closest available training stations. Missing second or third neighbor features are separately median-imputed, so an imputed PM2.5/distance pair need not represent a real station. Days with no eligible neighbor are not predicted. Weather is not included.

Training uses 3 fixed station-aware CV folds. Each fold rebuilds neighbor features from its fitting network and fits learned preprocessing on fitting data only. Boosting's early stopping also uses an internal station split and rebuilt network. No boosting fit reached its 2000-iteration ceiling. Do not replace it with a row-based early stopping split or use evaluation stations for stopping.

Validation covered **15285 days across 51 station-years**. The frozen forest's equal-station MAE is **21.64 days** versus **26.86 days** for prevalence, a **19.4%** improvement. Untuned boosting has **21.88 days**, so do not overstate the forest's small validation advantage. The sigmoid adjustment was worse: **22.44 days** and Brier **0.0855**, versus **21.64** and **0.0833** without adjustment. Keep that negative result.

Final test results for the frozen forest:

- Equal-station count MAE: **20.52 days**, station-bootstrap 95% interval **12.60 to 29.83**.
- Training prevalence: **23.55 days**. Nearest-station rule: **24.61 days**. Regularized logistic regression: **22.55 days**.
- Improvement over prevalence: **3.03 days**, or **12.9%**. The paired station-bootstrap 95% interval is **-2.74 to 8.41 days**. The provisional 20% target was not met.
- Daily Brier: **0.0793**. Average precision: **0.8269**. Diagnostic confusion matrix at 0.5 is `[[14486, 438], [1557, 2532]]`.
- Coverage: **19013 days**, **63 station-years**, and **10 stations**. Station-years have **13 to 365** covered days, median **330**. No valid test target day lacked an eligible network reading. This does not establish network coverage on days without a valid target.

The test results are covered-day estimates. Bootstrap intervals resample stations and have important limits with only 10 stations and possible spatial dependence.

## Interpretation and diagnostics

SHAP uses the fitted unadjusted selected forest after its fitted imputer, with a tree-path training reference. It explains class-1 probability, not log-odds. All **15285** validation days were explained. Base plus contributions reproduced predicted probabilities with maximum difference **7.66 × 10⁻¹⁵**. Global mean absolute contributions average within stations, then equally across stations. The beeswarm has one point per covered day, so its density reflects coverage. The three selected cases are HAYOVEL true positive, ASHALIM 2017 missed high day, and BAR_ILAN false positive. These are illustrations, not a representative sample. Correlated features can share SHAP credit. SHAP does not establish causes.

Error analysis includes station, season, neighbor distance, ASHALIM, and an optional coverage check. ASHALIM 2017 has **259 observed high days versus 73.64 expected on 318 covered days**. Its cause is unknown. Do not call the data wrong or remove the year solely because of prediction error. The coverage check is descriptive and does not establish a causal missingness effect.

The required Isolation Forest diagnostic was fitted using training features without labels. It was used to compare validation errors across unusualness groups. The highest-score group's Brier was **0.1213**, versus **0.0788** in the lowest, but class balance and station composition differ. Five stations span both extremes. Unusual inputs are not automatically bad data or prediction failures. The detector is not part of the final saved predictor.

Two additional experiments were explicitly requested after final test evaluation. They did not change the frozen forest:

1. **Isolation Forest score as a feature.** In each station-aware CV fold the detector and classifier were fitted only on fitting stations. Original versus added-score equal-station MAE: training-station OOF **22.14 vs 22.46**, validation **21.64 vs 21.56**, previously evaluated test **20.52 vs 20.94** days. Paired station-bootstrap intervals all include zero. This does not establish an improvement.
2. **Geographic clustering.** The user chose geographically close station groups, validation error comparison, and training-coordinate silhouette selection over 2–6 clusters. K-means fitted on the 30 training station coordinates selected 2 clusters. Validation MAE: **22.27 days across 7 stations** versus **20.19 across 3**. The user later requested exploratory reuse of test stations: **19.59 days across 8** versus **24.24 across 2**. The ordering reverses between sets. Small groups, coverage and other differences prevent a strong geographic conclusion.

The test stations in these experiments are **exploratory reuse**, not a new independent final test. Do not select or tune a replacement model based on them and present the same test as independent. A new independent evaluation of a revised model would require new independent data.

## Inference and reproducibility

- Model artifact: `artifacts/pm25_predictor.joblib`.
- Exported validation predictions: `artifacts/validation_predictions.csv`.
- Shared feature construction: `src/features.py`.
- Importable predictor and version checks: `src/inference.py`.
- Fresh-process validation verification: `verify_inference.py`.
- Retained sigmoid helper: `src/probability_calibration.py`.

The artifact contains the fitted median imputer and forest, training station coordinates, feature order, target and coverage metadata, and runtime versions. It accepts timezone-naive half-hour readings in the fixed UTC+2 convention for exactly the saved training network, X/Y in the inventory's metre-based coordinate reference, and a calendar year. Load only trusted model files. See the README for the example.

The verification checked the complete path **half-hour readings → features → reloaded model → probabilities**. In a fresh process, all **15285** exported validation predictions matched with maximum difference **4.44 × 10⁻¹⁶**. Focused checks also covered 36 versus 35 readings, leap years, no coverage, and invalid inputs. This verifies reproduction on those cases, not accuracy at every new location.

Python is pinned to **3.12.14** in `.python-version`. `pyproject.toml` and `uv.lock` pin project dependencies, including scikit-learn **1.9.0**, pandas **2.3.3**, NumPy **2.5.2**, SHAP **0.54.1**, and joblib **1.6.0**. Preferred local interpreter: `/opt/homebrew/Caskroom/miniforge/base/envs/datasci/bin/python`.

From the project root:

```sh
uv run --locked python run_checkpoint.py
uv run --locked python verify_inference.py
```

The runner creates a temporary kernel specification, executes the notebook, saves outputs, and uses a 600-second per-cell timeout. Jupyter may need local socket permission. The last test-cluster addition was executed from a fresh kernel in a temporary copy, including the existing test evaluation. Earlier inference verification also ran in a fresh kernel with the test cell skipped. After execution, the new findings cells were added to the actual notebook while preserving existing outputs. A final full run of the exact submitted notebook under `uv run --locked`, including a timed 30-minute check and review on another machine, is still pending.

## Repository notes

- Main notebook: `ML_final_project.ipynb`, currently **110 cells**.
- Inputs: `data/raw/PM25_2012_2019.zip`, `data/raw/station_inventory.json`, and tracked `data/station_matches.csv`. The older `data/station_name_matches.csv` is unused. Do not restore the discarded proposed-matches workflow.
- Sources: Technion data at `https://github.com/TCEEH/wkNNrImputation` and government station inventory linked in the README. The government's `_id` is a record ID, not the historical station number.
- `README.md` still calls this a checkpoint, describes the model as a candidate, says reuse terms need verification, and does not describe the final test and both later exploratory test comparisons accurately. The user has confirmed the data reuse terms. Update it in item 10 without inventing license details. The notebook's limitation note also still says reuse terms need verification and the split section still says the test stations remain locked for final evaluation, although evaluation has occurred. Review these stale statements with the user's requested disclosure preserved.
- `mlflow.db` is ignored. Preserve its history. Decide how to make relevant runs accessible to a reviewer without silently replacing or publishing unrelated history. Notebook outputs are already saved.
- `artifacts/`, `src/`, `.python-version`, and `verify_inference.py` are tracked. Raw data and local environment remain ignored. The user confirmed the terms are acceptable but has not requested a change to raw-data tracking.
- At handoff update, Git status was `main...origin/main` with no ahead/behind count. Latest commit: `ba56194`, `added 2 unsupervised experiments`. The only untracked file was `SESSION_HANDOFF.md`. Recheck status before making changes. Remote: `https://github.com/weissshay-maker/ML_air_pollution_project.git`.

The active project is outside the `DataScienceCourse` writable root in the current environment. Project writes require an escalated tool call. Prepare work in `/private/tmp` and guard against concurrent edits. Do not commit, push, reset, or edit unrelated coursework unless requested.
