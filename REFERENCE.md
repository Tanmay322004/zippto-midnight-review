# Review of the reference project

[The public repository](https://github.com/jashruti2019/zippto-night-owl) separates cleaning and metric SQL from analysis code, dashboards, tests and written decision material. Its README states the margin formula, the treatment of refunds and the action proposed for each city. This review is based on the visible repository tree and README. It is not a line-by-line audit of the other author's implementation.

| Review point | Independently verified result or addition |
|---|---|
| Published financial result | The supplied v1.1 inputs reproduce the published night and day margins to the paise and the eight-week loss to the displayed precision. |
| Decision to charge for delivery | Evaluate the price using contribution before fixed costs per assigned customer. Using the observed volume and adding ₹25 to each free order would ignore the demand response. |
| Recommendation to pause two markets | A full shutdown only improves contribution when enough store cost can be avoided. The control-demand estimates imply a minimum of roughly 56% in Gurugram and 59% in Hyderabad, before exit costs. |
| Mumbai versus Bengaluru | Bengaluru’s paid forecast stays above zero over the sampling interval. Mumbai’s spans zero. They merit different operating decisions. |
| Habit formation | Compare early and late differences using paired observations within the same users. A high repeat rate by itself cannot demonstrate an effect of launching service. |
| Delivery format | The dashboard uses aggregate data only, requires no model key, and can run offline. There is also a Streamlit entry point. |

The supplied cost sheet and question definitions are authoritative for this build. All code, reports, layouts and charts were prepared for this project. No files were copied from the linked GitHub repository.
