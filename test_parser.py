import pandas as pd

fail = pd.read_csv("output/parse_failures.csv")

print(fail.shape)
print()
print(fail.head(20))
