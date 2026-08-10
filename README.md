# Retail Store Cannibalization & Expansion Analytics

## Business problem
UrbanMart is a fictional Bengaluru grocery retailer deciding whether nearby 2025 stores create new demand or divert sales from existing shops. This MBA-friendly project estimates the trade-off using transparent, reproducible Python analysis.

## Dataset
The project creates **10 stores**, **5,000 customers**, and **50,000 transactions** from January 2024 to December 2025. Four neighbourhood stores open during 2025. Customer store choice is distance-weighted; a nearby opening adds a measured migration boost from the customer's original legacy store. Categories are Grocery, Beverages, Personal Care, Household, Snacks, and Fresh Produce.

**Important: every record is simulated.** It is suitable for learning and portfolio demonstration, not for reporting real business performance.

## Run the project
Use Python 3.10+ and install `pandas`, `numpy`, and `matplotlib` (optional: `scikit-learn` is not required). From this folder run:
```bash
python scripts/pipeline.py
```
The seed is fixed at **42**, so reruns reproduce the same results. The numbered scripts call the same stages individually.

## Methodology and KPIs
1. Generate geographically plausible Bengaluru customers and stores.
2. Validate missing values, duplicates, dates, revenue, IDs, and transactions occurring before a store opens.
3. Calculate monthly revenue, customer count and average transaction value.
4. For each existing/new store pair, compare 90 days before and after the opening. A customer is **Migrated** only when their primary pre-opening store is the existing store and their primary post-opening store is the new store; other labels are Retained, New, or Lost.
5. Use the Haversine formula for store-pair distance. `Cannibalized_Revenue` is post-opening revenue at the new store from migrated customers. `Cannibalization_Rate = Cannibalized_Revenue / New_Store_Revenue`; `Incremental_Revenue = New_Store_Revenue - Cannibalized_Revenue`.
6. Use correlation and a simple linear fit to describe association, never causality. The simplified DiD compares the nearest legacy store (treatment) with the most distant legacy store (control).

## Key findings from this simulation
- S08 has the largest measured incremental revenue (₹183,712) in its opening window.
- S07 has the highest average nearby-pair cannibalization rate (10.0%).
- Distance and cannibalization have a correlation of -0.67; the fitted slope is -0.0190 rate-points per km. This is an association in simulated data, not causal proof.
- The full pair-level results, including migration and revenue KPIs, are in `outputs/final_cannibalization_analysis.csv`.
- DiD estimates are reported per opening in `outputs/difference_in_differences.csv`.

## Business recommendations
1. Prioritise locations at least 3–5 km from the nearest comparable UrbanMart when local demand supports them.
2. Before opening within 3 km, forecast customer overlap and require enough incremental revenue to cover rent and launch costs.
3. Open in phases: measure the first 90 days, then adapt assortment, local offers and catchment marketing before further clustering.
4. Use differentiated store formats and assortment in dense clusters to reduce direct substitution.

## Assumptions and limitations
The data generation rules simplify real behaviour; no competitor, traffic, delivery, stock-out, seasonality beyond modest effects, or customer survey data are included. Primary-store assignment is based on spend within fixed 90-day windows. The DiD design assumes treatment and control would have followed parallel revenue trends and that there are no contemporaneous shocks; these assumptions are not proven here. The regression omits confounders and must not be interpreted causally.

## Deliverables
- `data/raw/`: generated source CSVs; `data/processed/`: QC-passed copies.
- `outputs/final_cannibalization_analysis.csv`: exact requested 14-field final table.
- `outputs/store_pair_analysis.csv`, `customer_migration_classification.csv`, and `difference_in_differences.csv`: supporting analysis.
- Six PNG charts in `outputs/`.
