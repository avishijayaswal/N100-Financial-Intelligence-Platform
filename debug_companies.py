import pandas as pd

df = pd.read_excel(
    "data/raw/companies.xlsx",
    header=1
)

df.columns = [
    str(col).strip().lower()
    for col in df.columns
]

print(df.dtypes)

print("\nFIRST 5 ROWS\n")
print(df.head())