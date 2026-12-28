# When do companies expect results before primary completion?

**43 of 218 trials** in this comparison list primary completion in 2028 or later. Each has a company announcement expected in a window that includes 2027. A company can share findings from one group while investigators continue to collect data for the main outcome. The gap by itself cannot tell you whether the company will miss its forecast.

[Download the 28 December 2026 CSV](readout-dates-2026-12-28.csv) · [Reproduce the counts and filter by ticker in Python](primary-completion.ipynb) · [Follow the calendar by email](https://newscience.ac/expected-trial-results?utm_source=github&utm_medium=analysis&utm_campaign=trial_dates)

## One trial with two dates

Inhibikase Therapeutics [expects an interim safety analysis](https://www.biospace.com/press-releases/inhibikase-therapeutics-announces-third-quarter-2026-financial-results-and-highlights-recent-activity) from Part A of IMPROVE-PAH in the first half of 2027. Its [registry entry](https://clinicaltrials.gov/study/NCT07365332) listed June 2029 for primary completion, when investigators expect to finish collecting data for the main outcome. The two dates refer to different events.

## What the file counts

We checked 296 upcoming results from 175 companies on 28 December 2026. A row is one expected announcement. We kept each company's stated window, including windows that span two years. The source link and report date are on each row.

- **219 announcements have a date comparison.** They cover 218 different registry numbers. [BELLA](https://clinicaltrials.gov/study/NCT06906341) appears twice because the company described results for two groups of patients.
- **77 have no comparison.** Two have a verified trial number outside the date dataset. For the other 75 we have no confirmed trial number. A blank date says nothing about whether a trial is on schedule.
- **35 trials** list primary completion in 2026, **140** in 2027 and **43** after 2027. We counted each registry number once, using [ClinicalTrials.gov](https://clinicaltrials.gov/) records dated 27 December. The column `primary_completion_actual` distinguishes a reported date from an estimate. Blank analysis descriptions mean that we have not separately labelled the analysis.

## Which registry dates changed?

For **54 of the 81 trials** with an earlier date on file, primary completion moved later by more than a month. The other 137 trials had no earlier date to compare. The comparison uses the oldest available plan in two archived copies of the registry. We used the last day of the month for dates recorded without a day, then counted differences greater than 30.44 days. The company announcement date plays no part in this calculation.

These are selected trials with upcoming results. A trial that finished on its original schedule may already have reported and left the calendar. Do not use this group to estimate how often clinical trials in general run late.

## Sources and reuse

[NewScience trial calendar](https://newscience.ac/expected-trial-results) and [trial history](https://newscience.ac/trial-delays). Earlier dates are from the [2 November 2022 snapshot by Panagiotis Nikolaos Lalagkas](https://doi.org/10.5281/zenodo.10058991) (CC BY 4.0) and the [18 June 2025 dataset by Louis Brulé Naudet](https://huggingface.co/datasets/louisbrulenaudet/clinical-trials) (Apache 2.0). The latter lacks month-only dates. We selected and joined records by trial number and added company announcements and the date comparison.

Cite the NewScience 28 December 2026 snapshot under [CC BY 4.0](../LICENSE). The dated file stays fixed. The [main calendar](../README.md) updates separately.
