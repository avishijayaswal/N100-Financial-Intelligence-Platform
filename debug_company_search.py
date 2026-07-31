import pandas as pd

companies = pd.read_excel(
    "data/raw/companies.xlsx",
    header=1
)

companies.columns = [
    str(c).strip().lower()
    for c in companies.columns
]

targets = [
    "ULTRACEMCO",
    "ZYDUSLIFE",
    "ZOMATO",
    "WIPRO",
    "UNIONBANK",
    "UNITDSPR",
    "VEDL",
    "VBL"
]

for t in targets:
    print("\nSearching:", t)

    matches = companies[
        companies["id"]
        .astype(str)
        .str.contains(
            t[:4],
            case=False,
            na=False
        )
    ]

    print(matches[["id", "company_name"]])