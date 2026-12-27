# Zippto Night Owl notebooks

Explore the [live Streamlit dashboard](https://zippto-midnight-review-cawac6nsvjrbm7abrsuy8n.streamlit.app/), then use the notebooks below to check the calculations. Read the saved results online or open an editable copy in Google Colab. Each notebook runs independently.

| Notebook | Read online | Run in Colab |
|---|---|---|
| [1_my_12_answers.ipynb](1_my_12_answers.ipynb) | [12 answers and their DuckDB queries](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/notebooks/index.html) | [Open notebook 1](https://colab.research.google.com/github/Tanmay322004/zippto-midnight-review/blob/main/notebooks/1_my_12_answers.ipynb) |
| [2_margin_and_experiment.ipynb](2_margin_and_experiment.ipynb) | [Margin, break-even demand and the fee experiment](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/notebooks/margin.html) | [Open notebook 2](https://colab.research.google.com/github/Tanmay322004/zippto-midnight-review/blob/main/notebooks/2_margin_and_experiment.ipynb) |

**For a walkthrough**, start with questions 6 and 12 in the first notebook. Then look at the city break-even chart and the weekly effect in the second. The fee was randomized. The decision to open at night was not.

## Reproduce the results

In Colab, select **Runtime → Run all**. A standalone notebook reads the [public summary data](../outputs/notebook_inputs.json) from the main branch on GitHub. A checkout reads that file locally and works offline once dependencies are installed.

For JupyterLab, use Python 3.12 and run these commands from the repository root.

```bash
python -m pip install -r requirements-notebooks.txt
python -m jupyter lab notebooks
```

The public calculations use counts, monetary totals, sums of squares and cross-products. These support checks of the reported arithmetic, uncertainty and weekly patterns. Repeating the cleaning and SQL from individual events requires the original inputs. When those files are present in `data/raw/`, notebook 1 executes all 12 queries and compares their results with the aggregate calculations.

## Check and refresh the saved views

The following check runs each notebook in a separate IPython process with only the public summary as input. It checks the experiment results against the published tables and leaves the notebooks unchanged.

```bash
python tests/notebooks.py --public
```

To refresh from the original v1.1 files, follow the [input instructions](../README.md#reproduce-the-analysis), then run the following commands in order.

```bash
python run_all.py
python tests/verify.py
python tests/notebooks.py --write
python src/notebook_pages.py
```

The last command builds the two standalone HTML pages in `docs/notebooks/`. Review the saved cell outputs and pages before publishing. Keep `data/raw/` private.
