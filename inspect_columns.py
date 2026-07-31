from src.analytics.clustering import load_latest_company_data

df = load_latest_company_data()

print(df.columns.tolist())
print(df.head())