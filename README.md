# NovaCart – Profitability Analysis

A winter consulting capstone on the profitability challenge of NovaCart, a **fictional** quick-commerce company.

## Project Overview

NovaCart faces a competitive shock while its newer stores lose what its mature metro stores earn. This project analyses store economics, compares three strategic options and recommends a primary path.

## Objectives

- Separate structural losses from the competitive shock
- Compare mature metro and new Tier-2 store economics
- Identify which stores can break even
- Compare three strategic options
- Recommend a path with KPIs and risk mitigation

## Key Results

| Metric | Mature Metro | New Tier-2 |
|---|---|---|
| Orders per day | 1,500 | 600 |
| Contribution per order | ₹17 | −₹52 |
| Daily contribution per store | ₹25,500 | −₹31,200 |

- Network contribution before the shock is about zero.
- About ₹30 per order is needed to break even after overheads.
- Newer stores need lower discounts and delivery costs, higher revenue per order and about 1,200 orders a day to break even (illustrative).

## Strategic Options

| Option | Score (out of 5) |
|---|---|
| A. Defend Share Through Scale | 2.75 |
| **B. Profitability First: Focus and Densify** | **4.35** |
| C. Operating Model Redesign | 3.10 |

## Recommendation

**Profitability First:** exit or pause weak cities, concentrate on strong metros and improve store economics. Add private labels gradually.

## Tools Used

Python, Pandas, Matplotlib, python-pptx, Jupyter Notebook and Microsoft PowerPoint

## Project Structure

```
data/             Input dataset
notebooks/        Exploratory analysis
src/              Python scripts
outputs/charts/   Generated charts
outputs/reports/  Supporting reports
presentation/     Final presentation
```

## How to Run

```bash
pip install -r requirements.txt
python src/calculations.py
python src/strategy_analysis.py
python src/recommendation.py
python src/risk_analysis.py
python src/final_insights.py
python src/create_presentation.py
```

## Note

The data is illustrative and represents two store types, not all NovaCart stores. Shock, break-even targets and option scores are analyst assumptions.