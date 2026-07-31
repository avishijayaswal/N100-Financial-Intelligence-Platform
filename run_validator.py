import pandas as pd

from src.etl.validator import DataValidator

validator = DataValidator()

companies = pd.DataFrame({
    "company_id": [1, 2, 2]
})

validator.check_dq01_company_id_uniqueness(companies)

validator.save_results(
    "output/validation_failures.csv"
)

print("Validation completed")