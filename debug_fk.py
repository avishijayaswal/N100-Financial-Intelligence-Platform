import pandas as pd

companies = pd.read_excel(
    "data/raw/companies.xlsx",
    header=1
)

pnl = pd.read_excel(
    "data/raw/profitandloss.xlsx",
    header=1
)

companies.columns = [
    str(c).strip().lower()
    for c in companies.columns
]

pnl.columns = [
    str(c).strip().lower()
    for c in pnl.columns
]

company_ids = set(
    companies["id"].astype(str)
)

pnl_ids = set(
    pnl["company_id"].astype(str)
)

missing = pnl_ids - company_ids

print("Missing IDs:")
print(list(missing)[:20])

print("\nCount:")
print(len(missing))