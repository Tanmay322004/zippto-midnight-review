# Review of the reference project

[The public repository](https://github.com/jashruti2019/zippto-night-owl) separates cleaning and metric SQL from analysis code, dashboards, tests and written decision material. Its README states the margin formula, the treatment of refunds and the action proposed for each city. The review covers the README, repository structure, both SQL transformations and the Python experiment and forecasting code. I did not run the other author’s pipeline.

| Review point | Independently verified result or addition |
|---|---|
| Published financial result | The supplied v1.1 inputs reproduce the published night and day margins to the paise and the eight-week loss to the displayed precision. |
| Decision to charge for delivery | Evaluate the price using contribution before fixed costs per assigned customer. Using the observed volume and adding ₹25 to each free order would ignore the demand response. |
| Recommendation to pause two markets | A full shutdown only improves contribution when enough store cost can be avoided. The control-demand estimates imply a minimum of roughly 56% in Gurugram and 59% in Hyderabad, before exit costs. |
| Mumbai versus Bengaluru | Bengaluru’s paid forecast stays above zero over the sampling interval. Mumbai’s spans zero. They merit different operating decisions. |
| Habit formation | Compare early and late differences using paired observations within the same users. A high repeat rate by itself cannot demonstrate an effect of launching service. |
| Delivery format | The [Streamlit dashboard](https://zippto-midnight-review-cawac6nsvjrbm7abrsuy8n.streamlit.app/) uses aggregate data and requires no model key. The HTML version also runs offline. |

## Differences in implementation

- [Reference cleaning SQL](https://github.com/jashruti2019/zippto-night-owl/blob/main/sql/01_clean.sql) uses SQLite, a city alias map and a fixed offset for UTC. This project resolves the store city against two other dimensions and converts to Asia/Kolkata in DuckDB. The independent pandas check uses a 330-minute offset and keeps the last physical copy, testing whether source choice changes the answers.
- [Reference margin SQL](https://github.com/jashruti2019/zippto-night-owl/blob/main/sql/02_margin.sql) generates a store calendar through the final order date. Here the horizon is set to all 56 days in the brief, so an entirely empty final date would still be charged. An in-memory test verifies the cost of an extra empty shift.
- [Reference analysis](https://github.com/jashruti2019/zippto-night-owl/blob/main/src/analysis.py) compares the first and second four-week periods for novelty. The present analysis examines the first two and last two weeks to emphasize the change at the ends of the launch window. The contrast is exploratory and weekly results are available for inspection.
- The reference evaluates a decaying treatment effect in addition to simpler demand models. This project's forecast uses one-step rolling validation of four simple baselines. Its four-week path is a staffing scenario and the uncertainty range is explicitly uncalibrated.

The supplied cost sheet and question definitions are authoritative for this build. All code, reports, layouts and charts were prepared for this project. No files were copied from the linked GitHub repository.
