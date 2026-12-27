# Zippto Night Owl | Should midnight delivery continue?

**End the blanket waiver.** Over eight weeks, 29,343 night deliveries lost ₹631,513 after store costs. Free delivery increased order frequency, but did not produce a clear conversion or daytime benefit. Each assigned free-delivery user generated ₹12.48 less contribution before fixed costs.

**[Open the Streamlit dashboard](https://zippto-midnight-review-cawac6nsvjrbm7abrsuy8n.streamlit.app/)** · [Decision report](docs/Zippto_Report.pdf) · [CFO memo](docs/Zippto_CFO_Memo.pdf) · [12 answers with SQL](outputs/answers.md) · [Walkthrough](WALKTHROUGH.md)

[Notebook folder and Colab links](notebooks/) · [Read the 12 SQL answers](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/notebooks/index.html) · [Read the margin and experiment notebook](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/notebooks/margin.html)

Both notebooks include saved results and run with the public summary data. With the original inputs, the first also executes the 12 SQL queries and compares each result with the summary calculation.

## Decision by city

| City | Observed night CM/order | Paid orders/shift* | Break-even orders/shift* | Proposed action |
|---|---:|---:|---:|---|
| Bengaluru | −₹1.77 | 42.64 | 37.20 | Run with the ₹25 fee |
| Mumbai | −₹9.41 | 36.70 | 37.14 | Four-week paid trial |
| Gurugram | −₹50.65 | 21.10 | 37.66 | Pause if avoidable costs exceed 56.04% of shift spending |
| Hyderabad | −₹52.14 | 21.47 | 36.35 | Pause if avoidable costs exceed 59.07% of shift spending |

*Scenario estimates scale each city's observed control users to the city's full assigned population. The operating decision depends on service quality, avoidable spending and demand after repricing. [Inspect the scenarios](outputs/scenarios.csv).

## Business results

| Metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Gross basket | ₹475.08 | ₹575.30 |
| On time | 80.31% | 66.58% |
| Refunded share of GMV | 2.72% | 1.81% |
| Contribution per order | −₹21.52 | ₹97.17 |

The night repeat rate was 85.72%. Repeat describes customers who already bought. The randomized offer increased orders per assigned user by **14.85%** (95% CI 10.09% to 19.83%). The lift fell from 36.57% in week 1 to −0.03% in week 8. Only the fee was randomized. The data cannot identify the impact of introducing night service itself.

## Where to review each requirement

| Requirement | Implementation and evidence |
|---|---|
| M1 Data quality | [Cleaning](sql/01_clean.sql), [audit](outputs/audit.csv), [validation](outputs/validation.csv), [aliases](outputs/city_map.csv), report p. 2 |
| M2 Unit economics | [Calendar and ledger](sql/02_economics.sql), [city × band](outputs/economics.csv), [city × hour](outputs/hour_city.csv), [refund sensitivity](outputs/refund_sensitivity.csv), pp. 3 and 6 |
| M3 Questions | [Answer table](outputs/answers.md), [CSV with SQL](outputs/answers.csv), [standalone SQL](docs/queries.sql), pp. 9–11 |
| M4 Experiment | [User panel](sql/04_users.sql), [Python analysis](src/experiment.py), [balance](outputs/balance.csv), [effects](outputs/experiment.csv), [weekly](outputs/weekly.csv), [adjusted](outputs/adjusted.csv), pp. 4–5 |
| M5 Dashboard | [Live app](https://zippto-midnight-review-cawac6nsvjrbm7abrsuy8n.streamlit.app/), [Streamlit source](streamlit_app.py), [aggregation](sql/06_dashboard.sql) |
| M6 CFO memo | [One page](docs/Zippto_CFO_Memo.pdf) |
| M7 AI judgment | Report p. 8, [verification](tests/verify.py) and [chat tests](tests/dashboard.cjs) |
| Bonus | [Daytime overlap](outputs/day_overlap.csv), [forecast](outputs/forecast.csv), [backtesting](outputs/backtest.csv), guided chat under Ask the data |

## Explore without installing anything

Open the [live dashboard](https://zippto-midnight-review-cawac6nsvjrbm7abrsuy8n.streamlit.app/) on Streamlit Community Cloud. It starts with night deliveries across all four cities. Filter by city, hour band, week and experiment group. Click a week, a city and then a store to drill down. Use Export CSV for the visible comparison table. Repeat is recomputed at each selection. The experiment and forecast pages always show their full study populations. The local, rule-based chat supports the dashboard metrics, group comparisons, a week, a city, and Q1 through Q12. No API key is required.

If Streamlit is unavailable, use the [backup dashboard](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/) or open `docs/index.html` locally.

## Run Streamlit locally

Use Python 3.12 in a fresh environment. No raw files are needed to serve the checked-in results.

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

The live app uses [streamlit_app.py](streamlit_app.py) on `main`. It displays the dashboard in `docs/index.html` and offers downloads of the report, CFO memo, answer table and SQL queries.

## Reproduce the analysis

The inputs are the supplied India AI Open Round 2, Zippto Night Owl v1.1 files. The private project bundle includes them. The public source excludes raw records. For a fresh public checkout, place the nine unmodified files listed in [the manifest](data/checksums.json) under `data/raw/`. Keep their original names including `README.md` and `questions.md`. The build checks their hashes to protect the release-specific text in the report.

```bash
python -m pip install -r requirements-analysis.txt
python run_all.py
python tests/verify.py
node tests/dashboard.cjs
```

The Python pipeline runs locally in DuckDB and writes CSVs, the answer table, dashboard and report. The last command uses Node 20+ without any packages. The report is an editorial analysis of this release. Its answer appendix, result tables and charts use generated data. Review the commentary before adapting it to a new period.

For SQL-only review, run [the combined script](docs/queries.sql) in a single DuckDB session from the project root. `outputs/answers.csv` includes the exact query text executed for each answer. `outputs/validation.csv` contains check SQL. `tests/verify.py` uses pandas to independently reproduce the answers and injects one empty shift only in memory.

## Definitions that change the result

- Report by order placement in IST. Night is [00:00, 04:00), launch is 28 September 2026, and the last complete week ends 22 November. Pre-launch begins 3 August.
- Normalize UTC and cities before selecting one event per full ID. Preserve the -R refund suffix through deduplication. Attach refunds to the original order, including those posted later.
- Net GMV equals GMV less linked refunds. AOV is gross GMV per delivery. The cost contract specifies revenue as 0.22 × (GMV − discount) + delivery fee. Subtract the hourly rider cost, ₹7 packaging and ₹2,300 per enabled store-night. No daytime fixed cost was supplied.
- Count a user as converted with at least one night delivery. Use all assignments for the primary frequency and variable contribution outcomes. Ratio intervals linearize at customer level. The CSV includes raw and Holm-adjusted p-values. The absolute intervals and relative log-ratio intervals are pointwise.
- Shared fixed costs make allocated margin a descriptive measure. For pricing decisions, compare variable contribution per assigned customer, then charge the entire network budget once in each rollout scenario.

## Reference and attribution

I reviewed the public [reference repository](https://github.com/jashruti2019/zippto-night-owl) for its project structure, published margin benchmark and business recommendation. This project rebuilds the results from the supplied data with original code and reporting. The city strategy quantifies avoidable-cost thresholds, includes an adjusted trial analysis and tests the weekly fade within customers. See [reference review](REFERENCE.md). Inter fonts are distributed with their [SIL Open Font License](assets/fonts/OFL.txt).
