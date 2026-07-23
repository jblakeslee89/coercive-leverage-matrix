# Coercive Leverage Matrix (CLM)

A framework for measuring economic leverage between the United States and China: which side holds usable coercive tools, how large they are, and how fast they are depreciating as the other side adapts.

The core idea is that economic leverage is a stock that decays. A tariff threat, an export control, or a critical-minerals restriction is worth the most the first time it is credible; each use triggers substitution, stockpiling, and trade diversion that shrink the tool. The CLM tracks both the magnitude of each side's tools and their depreciation rates, using observable market data (trade shares, mineral production and prices, investment flows, pass-through measures).

This is an independent research project by John Blakeslee. It is not a publication of, and does not represent the views of, any employer or institution.

## Repository layout

- `clm_params.py` — the measurement framework: tool definitions, magnitude and depreciation parameters
- `clm_compute.py` — computes the matrix from the assembled dataset
- `clm_dashboard.py` — generates the interactive dashboard
- `ceic_data_pull.py`, `ceic_search_script.py` — data assembly scripts (CEIC API)
- `ceic_pull_log.md` — series-level log of what was pulled and why
- `outputs/` — generated dashboard and scrollytelling pages
- `figures/` — static charts

## Data

Raw data files are not included. Most series come from CEIC, which is subscription-licensed and cannot be redistributed; the pull scripts and the series log document exactly what to fetch, so the dataset can be rebuilt with a CEIC API token (`export CEIC_TOKEN=...`). Public sources used alongside CEIC include UN Comtrade (semiconductor trade) and the AEI China Global Investment Tracker.

## Status

Working research code, under active development. Comments and issues welcome.
