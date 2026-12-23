# Retail Store Cannibalization & Expansion Analytics

## Business Problem

UrbanMart, a Bengaluru-based grocery retailer, is evaluating the impact of its 2025 store expansions to determine whether newly opened neighbourhood stores generate incremental customer demand or divert revenue from existing stores.

The objective is to quantify revenue cannibalization, identify customer migration patterns, measure incremental revenue, and develop data-driven recommendations for future store expansion.

## Dataset Overview

The project uses a Bengaluru-focused retail transaction dataset covering January 2024 to December 2025.

The dataset comprises:
- **10 retail stores** across different Bengaluru neighbourhoods.
- **5,000 customers** distributed geographically across the city.
- **50,000 retail transactions** recorded over 24 months.
- **4 new neighbourhood stores** introduced during 2025.
- **6 product categories:** Grocery, Beverages, Personal Care, Household, Snacks, and Fresh Produce.

Customer purchasing behaviour is modelled using geographical proximity and store preferences. New store openings incorporate customer migration patterns from nearby existing stores to measure the potential impact on their revenue.

*Dataset methodology: The underlying dataset is programmatically constructed using Bengaluru-based geographical references and realistic retail business parameters. It is designed for analytical demonstration rather than representing actual company transaction records.*

## Running the Project

**Requirements:**
- Python 3.10+
- pandas
- numpy
- matplotlib
- Optional: scikit-learn (not required)

**Execution:**

```bash
pip install pandas numpy matplotlib
python scripts/pipeline.py
```

## Methodology and Key Performance Indicators

### 1. Data Preparation and Geographical Mapping
- Map retail stores and customers across Bengaluru.
- Establish geographical relationships between stores and customer locations.
- Incorporate store-opening dates and customer purchasing preferences.

### 2. Data Quality and Validation
Perform data quality checks covering:
- Missing values and duplicate records.
- Transaction dates and date consistency.
- Revenue validation and customer/store ID integrity.
- Transactions occurring before the respective store opening dates.

### 3. Retail Performance Analysis

Calculate monthly performance metrics for individual stores:

- Monthly Revenue
- Active Customer Count
- Average Transaction Value (ATV)
- Revenue trends across pre-expansion and post-expansion periods.

### 4. Customer Migration Analysis

For every existing-store/new-store pair, compare customer behaviour across 90-day pre-opening and post-opening windows.

Customers are classified into four categories:

- **Migrated:** Customers whose primary pre-opening store was the existing store and whose primary post-opening store became the new store.
- **Retained:** Customers who continue primarily shopping at their original store.
- **New:** Customers who begin shopping at the new store without previously belonging to the existing store's primary customer base.
- **Lost:** Customers who no longer primarily shop at the existing store.

### 5. Cannibalization and Incremental Revenue Analysis

Use the Haversine formula to calculate geographical distances between existing and newly opened stores.

Key calculations:

- **Cannibalized Revenue:** Post-opening revenue generated at the new store by migrated customers.
- **Cannibalization Rate:** Cannibalized Revenue / New Store Revenue.
- **Incremental Revenue:** New Store Revenue - Cannibalized Revenue.

These metrics help distinguish revenue transferred from existing stores from revenue generated through additional customer demand.

### 6. Statistical Analysis and Difference-in-Differences

- Calculate correlation between store distance and cannibalization rates.
- Apply simple linear regression to examine the relationship between geographical proximity and revenue cannibalization.
- Implement a simplified Difference-in-Differences (DiD) analysis.
- Compare the nearest legacy store (treatment group) with the most distant legacy store (control group).

The statistical analysis identifies associations and potential expansion patterns; it does not establish causal relationships.

## Key Findings

The analysis identifies the following patterns:

| KPI / Finding | Result |
|---|---:|
| Highest incremental revenue | S08 |
| S08 incremental revenue | ₹183,712 |
| Highest average nearby-pair cannibalization rate | S07 |
| S07 cannibalization rate | 10.0% |
| Distance vs. cannibalization correlation | -0.67 |
| Linear regression slope | -0.0190 rate-points/km |

**Key Insights:**

1. S08 generated the highest measured incremental revenue during its opening window, indicating a comparatively stronger contribution beyond customer migration.
2. S07 recorded the highest average nearby-pair cannibalization rate, highlighting the potential revenue impact of geographical overlap.
3. The negative correlation of -0.67 indicates an inverse relationship between store distance and cannibalization.
4. The regression slope suggests that cannibalization tends to decline as the distance between stores increases.

These findings describe relationships within the constructed dataset and should not be interpreted as causal evidence.

**Detailed analysis is available in:**
- `outputs/final_cannibalization_analysis.csv`
- `outputs/difference_in_differences.csv`

## Business Recommendations

1. **Strategic Location Selection:** Prioritise locations approximately 3–5 km or more from comparable UrbanMart stores, subject to sufficient local demand and market potential.

2. **Customer Overlap Assessment:** Before opening a store within a 3 km radius of an existing outlet, evaluate customer overlap, migration potential and expected incremental revenue against rent and launch costs.

3. **Phased Store Expansion:** Introduce new outlets in phases and evaluate their first 90 days of performance before committing to additional locations.

4. **Differentiated Store Formats:** Introduce neighbourhood-specific product assortments, pricing strategies and store formats to minimise direct substitution.

5. **Catchment-Based Marketing:** Use customer migration patterns and geographical segmentation to design targeted campaigns that attract new customers rather than simply transferring existing demand.

## Assumptions and Limitations

- Customer purchasing behaviour is modelled using geographical proximity and store preferences.
- Customer migration is determined through primary-store assignment based on spending within fixed 90-day windows.
- Competitor activity, traffic conditions, delivery penetration, stock-outs and detailed customer survey responses are not incorporated.
- Seasonal variations are represented only through modest adjustments.
- The DiD methodology assumes parallel pre-intervention trends between treatment and control groups. This assumption has not been empirically established.
- Regression analysis does not account for all potential confounding variables.
- Results are intended to demonstrate analytical methodology and support business decision-making exercises, not establish actual UrbanMart performance.

## Project Deliverables

### Data
- `data/raw/` – Original dataset files.
- `data/processed/` – Validated and quality-checked datasets.

### Analysis Outputs
- `outputs/final_cannibalization_analysis.csv` – Final 14-field analytical output.
- `outputs/store_pair_analysis.csv` – Existing/new store pair-level analysis.
- `outputs/customer_migration_classification.csv` – Customer migration classifications.
- `outputs/difference_in_differences.csv` – Store-level DiD estimates.

### Visualizations
Six analytical PNG charts covering:
- Store-level revenue performance.
- Customer migration patterns.
- Revenue cannibalization.
- Incremental revenue.
- Distance versus cannibalization.
- Difference-in-Differences analysis.
