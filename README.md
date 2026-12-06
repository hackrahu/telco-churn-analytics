# Telecom Customer Churn Analytics

An end-to-end data analytics project: load telecom customer data into a **SQL database**, query and clean it with **Python**, find out **who churns and why**, quantify the revenue at stake, and turn the findings into **retention recommendations** presented in PowerPoint.

**Business question:** *Which customers are leaving, what do they have in common, how much revenue is at stake, and what should the company do about it?*

![Churn by contract](images/02_churn_by_contract.png)

## Key findings

| Finding | Evidence |
|---|---|
| Churn is costly | 26.5% of 7,043 customers churned, taking **$139,131 a month (30.5% of revenue)** |
| Contract type is the biggest lever | Month-to-month churn 42.7%, one-year 11.3%, two-year 2.8% |
| The first year is the danger zone | 47.4% churn in months 0 to 12; 55% of all churners leave in year one |
| One segment dominates | Month-to-month **fiber** customers: 30% of customers, **62% of churners**, 54.6% churn |
| Payment method matters | Electronic check 45.3% vs autopay 16.0% |
| Support goes with staying | Tech support or online security: about 15% churn vs about 42% without |
| Gender does not matter | 0.8-point gap |

**Recommendations:** move customers to longer contracts, run a first-year onboarding programme, investigate and defend the fiber segment, push autopay, A/B test free security and tech-support trials, and build a churn watchlist. Details are in the notebook (Stage 8) and the presentation.

## Project structure

```
telco-churn-analytics/
├── data/
│   ├── raw/Telco-Customer-Churn.csv        # original dataset (never edited)
│   ├── raw/telco_churn.sqlite              # SQL database built from the CSV
│   └── processed/telco_churn_clean.csv     # cleaned, feature-engineered data
├── sql/queries.sql                         # all SQL queries, one named block each
├── notebooks/telco_churn_analysis.ipynb    # the full analysis, stage by stage
├── src/
│   ├── build_database.py                   # CSV -> 3 related SQLite tables
│   ├── sql_utils.py                        # connect, load named queries, run query
│   └── build_presentation.py               # builds the PowerPoint from the data
├── images/                                 # 11 charts exported by the notebook
├── reports/Telco_Churn_Analytics.pptx      # final presentation (20 slides)
├── requirements.txt
└── README.md
```

## Workflow

| Stage | What happens |
|---|---|
| 1. Setup | Libraries, folders, plotting style |
| 2. SQL connection | `sqlite3` + 3-table JOIN loaded into Pandas |
| 3. Cleaning | Found `total_charges` stored as text with 11 hidden blanks (all brand-new customers, tenure 0); fixed types and labels; 7 quality checks |
| 4. Feature engineering | `churn_flag`, `tenure_group`, `num_services`, `charge_band`, `risk_segment` (`np.select`), `mrr_lost` |
| 5. EDA | Churn rate by group, factor ranking, pivot tables, revenue at stake, add-on effects with contract held constant |
| 6. Visualisation | 11 charts: donut, bars, histograms, boxplot, KDE, two heatmaps |
| 7. SQL analysis | JOIN, GROUP BY, HAVING, CASE, UNION ALL, subquery and a parameterised query, each cross-checked against Pandas |
| 8. Insights | Findings, recommendations, limitations |
| 9. Presentation | `python src/build_presentation.py` |

## Tech stack

Python · SQLite / SQL · Pandas · NumPy · Matplotlib · Seaborn · Jupyter · python-pptx

## How to run

```bash
git clone https://github.com/<your-username>/telco-churn-analytics.git
cd telco-churn-analytics

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/build_database.py                              # optional: rebuilds the SQLite file
jupyter notebook notebooks/telco_churn_analysis.ipynb     # run all cells
python src/build_presentation.py                          # rebuild the PowerPoint
```

The notebook rebuilds the database automatically if the SQLite file is missing. On **Google Colab**, clone the repository in a cell, `%cd telco-churn-analytics/notebooks`, and open the notebook.

## Dataset

[IBM Telco Customer Churn](https://github.com/IBM/telco-customer-churn-on-icp4d): 7,043 customers of a fictional California telecom company, with demographics, services, contract, billing and a churn label (customers who left in the last month). It is a widely used public sample dataset (the IBM repository is Apache-2.0 licensed), realistic but not a real operator's confidential data. Please credit IBM when you publish.

## Limitations

- **Association is not causation.** Customers choose their contract and add-ons, so the recommendations are hypotheses to test with A/B experiments.
- **Fiber is tied to price** (about $91 vs $58 for DSL), so reliability, price and competition cannot be separated.
- **A snapshot.** There are no dates, reasons for leaving, or cost data, so no trends and no profit analysis.

## Next steps

Train a predictive model (for example logistic regression with scikit-learn) to score every customer's churn risk. The clean dataset and engineered features are ready for it.

---

## Uploading to GitHub

1. Create an empty repository named `telco-churn-analytics` on GitHub (no README or .gitignore).
2. From the project folder:

```bash
git init
git add .
git commit -m "Add telecom churn analytics project"
git branch -M main
git remote add origin https://github.com/<your-username>/telco-churn-analytics.git
git push -u origin main
```

3. Check that the notebook shows its charts and the README image appears.
4. Add topics such as `data-analytics`, `churn`, `python`, `sql`, `pandas`, and pin the repository.
5. Resume line: *"Analysed 7,043 telecom customers with SQL and Python; found month-to-month fiber customers drive 62% of churn and $139K of monthly revenue loss; recommended six retention actions."*
