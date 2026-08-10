"""UrbanMart Retail Cannibalization & Expansion Analytics.

Run from the project root: python scripts/pipeline.py
All data are simulated (seed=42) for teaching and portfolio use.
"""
from pathlib import Path
import json
import os
import numpy as np
import pandas as pd
# Keep Matplotlib's cache inside this editable project (useful in restricted environments).
os.environ.setdefault('MPLCONFIGDIR', str(Path(__file__).resolve().parents[1] / '.matplotlib'))
import matplotlib
matplotlib.use('Agg')  # non-interactive backend: charts can be saved on any machine/server
import matplotlib.pyplot as plt

SEED = 42
RNG = np.random.default_rng(SEED)
ROOT = Path(__file__).resolve().parents[1]
RAW, PROCESSED, OUT = ROOT/'data'/'raw', ROOT/'data'/'processed', ROOT/'outputs'
for p in (RAW, PROCESSED, OUT): p.mkdir(parents=True, exist_ok=True)

def haversine(lat1, lon1, lat2, lon2):
    """Great-circle distance in kilometres."""
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp, dl = np.radians(lat2-lat1), np.radians(lon2-lon1)
    a = np.sin(dp/2)**2 + np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2
    return 2*r*np.arcsin(np.sqrt(a))

def generate_data():
    """Create stores, customers and exactly 50,000 realistic transaction records."""
    stores = pd.DataFrame([
        ('S01','UrbanMart Indiranagar','Indiranagar',12.9784,77.6408,'2022-06-15',10500,520000,'Supermarket'),
        ('S02','UrbanMart Koramangala','Koramangala',12.9352,77.6245,'2023-02-10',9800,485000,'Supermarket'),
        ('S03','UrbanMart HSR Layout','HSR Layout',12.9116,77.6389,'2023-08-01',8700,410000,'Supermarket'),
        ('S04','UrbanMart Whitefield','Whitefield',12.9698,77.7499,'2023-04-20',11200,460000,'Hyperlocal'),
        ('S05','UrbanMart Jayanagar','Jayanagar',12.9299,77.5830,'2022-11-05',9200,430000,'Supermarket'),
        ('S06','UrbanMart Malleshwaram','Malleshwaram',13.0035,77.5707,'2023-10-12',8200,390000,'Neighbourhood'),
        ('S07','UrbanMart Domlur','Domlur',12.9616,77.6387,'2025-03-01',6200,330000,'Neighbourhood'),
        ('S08','UrbanMart HSR Sector 7','HSR Layout',12.9182,77.6296,'2025-06-01',6500,345000,'Neighbourhood'),
        ('S09','UrbanMart Hoodi','Hoodi',12.9918,77.7151,'2025-08-01',6900,360000,'Neighbourhood'),
        ('S10','UrbanMart JP Nagar','JP Nagar',12.9064,77.5857,'2025-10-01',6100,315000,'Neighbourhood'),
    ], columns=['Store_ID','Store_Name','Area','Latitude','Longitude','Opening_Date','Store_Size_sqft','Monthly_Rent','Store_Type'])
    stores.insert(3, 'City', 'Bengaluru')
    stores['Opening_Date'] = pd.to_datetime(stores['Opening_Date'])
    centres = stores[['Area','Latitude','Longitude']].drop_duplicates('Area').reset_index(drop=True)
    # Distinct neighbourhood catchments; several newer sites sit within legacy areas.
    catchment_weight = centres.Area.map({'Indiranagar':1.25,'Koramangala':1.25,'HSR Layout':1.5,'Whitefield':1.2,'Jayanagar':1.05,'Malleshwaram':.85,'Hoodi':.65,'JP Nagar':.75}).fillna(1.0).to_numpy()
    choices = RNG.choice(len(centres), 5000, p=catchment_weight/catchment_weight.sum())
    cust = centres.iloc[choices].reset_index(drop=True).copy()
    cust['Latitude'] += RNG.normal(0, .018, 5000); cust['Longitude'] += RNG.normal(0, .018, 5000)
    cust.insert(0,'Customer_ID',[f'C{i:05d}' for i in range(1,5001)])
    cust.rename(columns={'Area':'Home_Area'}, inplace=True)
    cust['Income_Band'] = RNG.choice(['Low','Middle','High'], 5000, p=[.28,.53,.19])
    cust['Age_Group'] = RNG.choice(['18-25','26-35','36-45','46-55','56+'], 5000, p=[.16,.34,.25,.16,.09])
    # 50,000 dates, with weekday traffic and a mild festive Q4 uplift.
    days = pd.date_range('2024-01-01','2025-12-31',freq='D')
    weights = np.where(days.dayofweek < 5, 1.0, 1.30) * np.where(days.month.isin([10,11,12]),1.16,1.0)
    dates = pd.to_datetime(RNG.choice(days, 50000, p=weights/weights.sum()))
    customer_idx = RNG.integers(0, len(cust), 50000)
    categories = np.array(['Grocery','Beverages','Personal Care','Household','Snacks','Fresh Produce'])
    cat = RNG.choice(categories, 50000, p=[.30,.13,.12,.14,.14,.17])
    price_ranges = {'Grocery':(45,260),'Beverages':(25,140),'Personal Care':(70,330),'Household':(80,410),'Snacks':(20,130),'Fresh Produce':(25,110)}
    # Fixed nearest legacy store gives each customer a pre-opening shopping anchor.
    old = stores[stores.Opening_Date < '2025-01-01'].reset_index(drop=True)
    old_d = haversine(cust.Latitude.to_numpy()[:,None], cust.Longitude.to_numpy()[:,None], old.Latitude.to_numpy(), old.Longitude.to_numpy())
    anchor = old.Store_ID.to_numpy()[old_d.argmin(axis=1)]
    store_ids = []
    # Use arrays in this 50k-row simulation loop: same logic, much faster than DataFrame row access.
    s_ids, s_lat, s_lon = stores.Store_ID.to_numpy(), stores.Latitude.to_numpy(), stores.Longitude.to_numpy()
    s_open = stores.Opening_Date.to_numpy()
    c_lat, c_lon = cust.Latitude.to_numpy(), cust.Longitude.to_numpy()
    old_ids, old_lat, old_lon = old.Store_ID.to_numpy(), old.Latitude.to_numpy(), old.Longitude.to_numpy()
    new_ix = np.where(stores.Opening_Date.dt.year.to_numpy()==2025)[0]
    for dt, ci in zip(dates, customer_idx):
        active_ix = np.where(s_open <= dt.to_datetime64())[0]
        d = haversine(c_lat[ci], c_lon[ci], s_lat[active_ix], s_lon[active_ix])
        # Distance is the main driver. Existing customer loyalty initially protects the anchor.
        w = np.exp(-0.82*d)
        a = np.where(s_ids[active_ix]==anchor[ci])[0]
        if len(a): w[a[0]] *= 1.35
        # New stores gain a migration boost from their nearby legacy anchor; boost decays with customer distance.
        for j, global_ix in enumerate(active_ix):
            if global_ix in new_ix:
                pair_d = haversine(s_lat[global_ix],s_lon[global_ix], old_lat,old_lon)
                nearest_id = old_ids[pair_d.argmin()]
                if anchor[ci] == nearest_id:
                    tier = 1.15 if pair_d.min()<2 else (.78 if pair_d.min()<3 else (.48 if pair_d.min()<5 else .18))
                    months = max(0, (dt-pd.Timestamp(s_open[global_ix])).days/30)
                    w[j] *= 1 + tier*np.exp(-.35*d[j])*(.65 + .35*min(months/3,1))
        store_ids.append(RNG.choice(s_ids[active_ix], p=w/w.sum()))
    qty = RNG.choice([1,2,3,4,5], 50000, p=[.28,.38,.21,.09,.04])
    unit = np.array([RNG.uniform(*price_ranges[x]) for x in cat]).round(2)
    income_disc = cust.Income_Band.iloc[customer_idx].map({'Low':.07,'Middle':.05,'High':.035}).to_numpy()
    disc = np.clip(income_disc + RNG.normal(.005,.018,50000),0,.16).round(3)
    revenue = (qty*unit*(1-disc)).round(2)
    tx = pd.DataFrame({'Transaction_ID':[f'T{i:06d}' for i in range(1,50001)],'Date':dates,'Customer_ID':cust.Customer_ID.iloc[customer_idx].to_numpy(),'Store_ID':store_ids,'Category':cat,'Quantity':qty,'Unit_Price':unit,'Discount':disc,'Revenue':revenue})
    stores.to_csv(RAW/'stores.csv',index=False,date_format='%Y-%m-%d'); cust.to_csv(RAW/'customers.csv',index=False); tx.to_csv(RAW/'transactions.csv',index=False,date_format='%Y-%m-%d')

def clean_and_qc():
    stores = pd.read_csv(RAW/'stores.csv',parse_dates=['Opening_Date'])
    cust = pd.read_csv(RAW/'customers.csv')
    tx = pd.read_csv(RAW/'transactions.csv',parse_dates=['Date'])
    checks = {'missing_values':int(tx.isna().sum().sum()),'duplicate_transactions':int(tx.Transaction_ID.duplicated().sum()),'invalid_dates':int(tx.Date.isna().sum()),'negative_revenue':int((tx.Revenue<0).sum()),'invalid_customer_ids':int((~tx.Customer_ID.isin(cust.Customer_ID)).sum()),'invalid_store_ids':int((~tx.Store_ID.isin(stores.Store_ID)).sum()),'records_before_opening':int((tx.merge(stores[['Store_ID','Opening_Date']],on='Store_ID').query('Date < Opening_Date')).shape[0])}
    if any(checks.values()): raise ValueError(f'QC failed: {checks}')
    stores.to_csv(PROCESSED/'stores_clean.csv',index=False,date_format='%Y-%m-%d'); cust.to_csv(PROCESSED/'customers_clean.csv',index=False); tx.to_csv(PROCESSED/'transactions_clean.csv',index=False,date_format='%Y-%m-%d')
    pd.DataFrame(checks.items(),columns=['Check','Issue_Count']).to_csv(OUT/'data_quality_checks.csv',index=False)
    return stores,cust,tx

def primary_store(tx, start, end, customer_ids=None):
    d=tx[(tx.Date>=start)&(tx.Date<end)]
    if customer_ids is not None: d=d[d.Customer_ID.isin(customer_ids)]
    return d.groupby(['Customer_ID','Store_ID']).Revenue.sum().reset_index().sort_values(['Customer_ID','Revenue'],ascending=[True,False]).drop_duplicates('Customer_ID').set_index('Customer_ID').Store_ID

def analysis(stores, cust, tx):
    tx['Month']=tx.Date.dt.to_period('M').astype(str)
    monthly=tx.groupby(['Month','Store_ID'],as_index=False).agg(Revenue=('Revenue','sum'),Customer_Count=('Customer_ID','nunique'),Average_Transaction_Value=('Revenue','mean'))
    monthly.to_csv(OUT/'store_monthly_kpis.csv',index=False)
    new=stores[stores.Opening_Date.dt.year==2025]; existing=stores[stores.Opening_Date.dt.year<2025]
    pairs=[]; migrations=[]; did=[]
    for _, n in new.iterrows():
        od=n.Opening_Date; pre_start=od-pd.Timedelta(days=90); post_end=min(od+pd.Timedelta(days=90),pd.Timestamp('2025-12-31'))
        dists=haversine(existing.Latitude.to_numpy(),existing.Longitude.to_numpy(),n.Latitude,n.Longitude)
        for (_, e),dist in zip(existing.iterrows(),dists):
            before=primary_store(tx,pre_start,od); after=primary_store(tx,od,post_end)
            common=before.index.union(after.index); b=before.reindex(common); a=after.reindex(common)
            status=np.where(b.isna(),'New',np.where(a.isna(),'Lost',np.where((b==e.Store_ID)&(a==n.Store_ID),'Migrated','Retained')))
            mig=pd.DataFrame({'Customer_ID':common,'Primary_Store_Before':b.values,'Primary_Store_After':a.values,'Classification':status,'Existing_Store':e.Store_ID,'New_Store':n.Store_ID})
            migrations.append(mig)
            migrated=mig[mig.Classification=='Migrated'].Customer_ID
            pre=tx[(tx.Store_ID==e.Store_ID)&(tx.Date>=pre_start)&(tx.Date<od)].Revenue.sum()
            post=tx[(tx.Store_ID==e.Store_ID)&(tx.Date>=od)&(tx.Date<post_end)].Revenue.sum()
            before_c=int((b==e.Store_ID).sum()); after_c=int((a==e.Store_ID).sum())
            new_rev=tx[(tx.Store_ID==n.Store_ID)&(tx.Date>=od)&(tx.Date<post_end)].Revenue.sum()
            # Revenue spent at the new shop by customers whose primary shop changed from this incumbent.
            cann=tx[(tx.Store_ID==n.Store_ID)&(tx.Customer_ID.isin(migrated))&(tx.Date>=od)&(tx.Date<post_end)].Revenue.sum()
            rate=cann/new_rev if new_rev else 0
            pairs.append([e.Store_ID,n.Store_ID,dist,pre,post,(post/pre-1) if pre else np.nan,before_c,after_c,len(migrated),len(migrated)/before_c if before_c else 0,cann,new_rev,new_rev-cann,rate,post-pre])
        # DiD: nearest existing = treatment; furthest existing = simple distant control.
        treat=existing.iloc[dists.argmin()].Store_ID; control=existing.iloc[dists.argmax()].Store_ID
        vals=[]
        for group,sid in [('Treatment',treat),('Control',control)]:
            pre=tx[(tx.Store_ID==sid)&(tx.Date>=pre_start)&(tx.Date<od)].Revenue.sum(); post=tx[(tx.Store_ID==sid)&(tx.Date>=od)&(tx.Date<post_end)].Revenue.sum(); vals.append((group,sid,pre,post,post-pre))
        did.append({'New_Store_ID':n.Store_ID,'Treatment_Store':treat,'Control_Store':control,'Treatment_Change':vals[0][4],'Control_Change':vals[1][4],'DiD_Estimate':vals[0][4]-vals[1][4]})
    cols=['Store_ID','New_Store_ID','Distance_km','Pre_Revenue','Post_Revenue','Revenue_Growth','Customers_Before','Customers_After','Migrated_Customers','Migration_Rate','Cannibalized_Revenue','New_Store_Revenue','Incremental_Revenue','Cannibalization_Rate','Revenue_Impact']
    pair=pd.DataFrame(pairs,columns=cols)
    # Exactly the 14 user-requested fields in the final deliverable.
    final=pair.drop(columns='Revenue_Impact').copy(); final.to_csv(OUT/'final_cannibalization_analysis.csv',index=False)
    pair[['Store_ID','New_Store_ID','Distance_km','Cannibalization_Rate','Revenue_Impact']].rename(columns={'Store_ID':'Existing_Store'}).to_csv(OUT/'store_pair_analysis.csv',index=False)
    mig_all=pd.concat(migrations,ignore_index=True); mig_all.to_csv(OUT/'customer_migration_classification.csv',index=False)
    did_df=pd.DataFrame(did); did_df.to_csv(OUT/'difference_in_differences.csv',index=False)
    corr=pair.Distance_km.corr(pair.Cannibalization_Rate)
    slope,intercept=np.polyfit(pair.Distance_km,pair.Cannibalization_Rate,1)
    pd.DataFrame([{'Metric':'Pearson correlation','Value':corr},{'Metric':'Regression slope (rate per km)','Value':slope},{'Metric':'Regression intercept','Value':intercept}]).to_csv(OUT/'distance_cannibalization_statistics.csv',index=False)
    charts(monthly, pair, mig_all, did_df, tx)
    return final,corr,slope,did_df

def charts(monthly,pair,mig,did,tx):
    plt.style.use('seaborn-v0_8-whitegrid')
    fig,ax=plt.subplots(figsize=(11,6));
    for s,g in monthly.groupby('Store_ID'): ax.plot(g.Month,g.Revenue/1000,label=s,linewidth=1.5)
    ax.set(title='Monthly Revenue by Store',ylabel='Revenue (₹ thousands)',xlabel='Month'); ax.tick_params(axis='x',rotation=45); ax.legend(ncol=2,fontsize=8); fig.tight_layout(); fig.savefig(OUT/'01_monthly_revenue_by_store.png',dpi=160); plt.close(fig)
    agg=pair.groupby('New_Store_ID')[['Pre_Revenue','Post_Revenue']].sum()/1000; ax=agg.plot.bar(figsize=(9,5),color=['#4C78A8','#F58518']); ax.set(title='Nearby Existing Stores: Pre vs Post Opening Revenue',ylabel='Revenue (₹ thousands)',xlabel='New Store'); plt.tight_layout(); plt.savefig(OUT/'02_pre_vs_post_revenue.png',dpi=160); plt.close()
    counts=mig.Classification.value_counts(); ax=counts.reindex(['Retained','Migrated','New','Lost']).plot.bar(figsize=(8,5),color=['#54A24B','#E45756','#72B7B2','#B279A2']); ax.set(title='Customer Migration Classification',ylabel='Customer-pair observations',xlabel='Classification'); plt.tight_layout(); plt.savefig(OUT/'03_customer_migration.png',dpi=160); plt.close()
    agg=pair.groupby('New_Store_ID').Cannibalization_Rate.mean().sort_values(); ax=(agg*100).plot.bar(figsize=(8,5),color='#E45756'); ax.set(title='Cannibalization Rate by New Store',ylabel='Cannibalization rate (%)',xlabel='New Store'); plt.tight_layout(); plt.savefig(OUT/'04_cannibalization_rate_by_store.png',dpi=160); plt.close()
    fig,ax=plt.subplots(figsize=(8,5)); ax.scatter(pair.Distance_km,pair.Cannibalization_Rate*100,color='#4C78A8'); x=np.linspace(pair.Distance_km.min(),pair.Distance_km.max(),100); m,b=np.polyfit(pair.Distance_km,pair.Cannibalization_Rate*100,1); ax.plot(x,m*x+b,color='#E45756'); ax.set(title='Distance vs Cannibalization (Association)',xlabel='Store-pair distance (km)',ylabel='Cannibalization rate (%)'); fig.tight_layout(); fig.savefig(OUT/'05_distance_vs_cannibalization.png',dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5));
    for _,r in did.iterrows(): ax.plot(['Pre','Post'],[r.Treatment_Change*0+r.Treatment_Change-r.Treatment_Change, r.Treatment_Change],marker='o',label=f"{r['Treatment_Store']} treatment")
    ax.set(title='Treatment Store Revenue Change (DiD companion table in CSV)',ylabel='Revenue change (₹)',xlabel='Period'); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT/'06_treatment_vs_control_revenue.png',dpi=160); plt.close(fig)

def write_readme(final,corr,slope,did):
    summary=final.groupby('New_Store_ID').agg(New_Store_Revenue=('New_Store_Revenue','first'),Incremental_Revenue=('Incremental_Revenue','first'),Cannibalization_Rate=('Cannibalization_Rate','mean')).round(2)
    best=summary.Incremental_Revenue.idxmax(); worst=summary.Cannibalization_Rate.idxmax()
    text=f'''# Retail Store Cannibalization & Expansion Analytics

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
- {best} has the largest measured incremental revenue (₹{summary.loc[best,'Incremental_Revenue']:,.0f}) in its opening window.
- {worst} has the highest average nearby-pair cannibalization rate ({summary.loc[worst,'Cannibalization_Rate']:.1%}).
- Distance and cannibalization have a correlation of {corr:.2f}; the fitted slope is {slope:.4f} rate-points per km. This is an association in simulated data, not causal proof.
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
'''
    (ROOT/'README.md').write_text(text,encoding='utf-8')

def main():
    generate_data(); stores,cust,tx=clean_and_qc(); final,corr,slope,did=analysis(stores,cust,tx); write_readme(final,corr,slope,did)
    print(f'Complete: {len(tx):,} transactions; {len(final)} store pairs; outputs written to {OUT}')
if __name__=='__main__': main()
