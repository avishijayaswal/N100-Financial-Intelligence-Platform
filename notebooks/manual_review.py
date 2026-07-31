import sqlite3
import pandas as pd


# CONNECT DB

conn = sqlite3.connect("nifty100.db")


# COMPANIES 

companies_to_check = [
    "TATACONSUM",
    "BAJAJ-AUTO",
    "SBILIFE",
    "DMART",
    "JSWENERGY"
]


# STORAGE FOR FINAL REPORT

report = []


# CORE CHECK FUNCTION

def audit_company(company_id):

    # P&L
    pnl = pd.read_sql(f"""
        SELECT COUNT(DISTINCT year) as pnl_years
        FROM profitandloss
        WHERE company_id = '{company_id}'
    """, conn)

    # Balance sheet
    bs = pd.read_sql(f"""
        SELECT COUNT(DISTINCT year) as bs_years
        FROM balancesheet
        WHERE company_id = '{company_id}'
    """, conn)

    # cashflow
    cf = pd.read_sql(f"""
        SELECT COUNT(DISTINCT year) as cf_years
        FROM cashflow
        WHERE company_id = '{company_id}'
    """, conn)

    # Actual years (P&L reference)
    years = pd.read_sql(f"""
        SELECT DISTINCT year
        FROM profitandloss
        WHERE company_id = '{company_id}'
        ORDER BY year
    """, conn)

    pnl_y = pnl["pnl_years"][0]
    bs_y = bs["bs_years"][0]
    cf_y = cf["cf_years"][0]

    
    # RULE CHECKS
    
    status = "PASS"

    if abs(pnl_y - bs_y) > 0:
        status = "FAIL"
    if abs(pnl_y - cf_y) > 1:
        status = "FAIL"

    
    # PRINT REPORT
    
    print("\n" + "="*70)
    print(f" COMPANY: {company_id}")
    print("="*70)

    print(f"P&L Years: {pnl_y}")
    print(f"BS Years: {bs_y}")
    print(f"CF Years: {cf_y}")

    print("\nYears Snapshot:")
    print(years)

    print(f"\n STATUS: {status}")

   
    report.append([company_id, pnl_y, bs_y, cf_y, status])


# RUN ALL COMPANIES

for c in companies_to_check:
    audit_company(c)


# FINAL SUMMARY TABLE

summary_df = pd.DataFrame(report, columns=[
    "company_id",
    "pnl_years",
    "bs_years",
    "cf_years",
    "status"
])

print("\n\n FINAL AUDIT SUMMARY")
print(summary_df)


summary_df.to_csv("output/day6_final_audit.csv", index=False)

print("\n AUDIT COMPLETE → CSV GENERATED")