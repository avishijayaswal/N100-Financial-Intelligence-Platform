import pandas as pd

companies = pd.read_excel(
    "data/raw/companies.xlsx",
    header=1
)

companies.columns = [
    str(c).strip().lower()
    for c in companies.columns
]

print(companies["id"].tolist())