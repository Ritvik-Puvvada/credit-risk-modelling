"""How data/loans.csv.gz was made. You do not need to run this.

Source: public Lending Club loan files, collected at
https://github.com/kuhnrl30/LendingClubData (snapshot of late 2017).
Usage: pip install pyreadr, then python prepare_data.py path/to/LendingClubData/data
"""
import sys

import pandas as pd
import pyreadr

COLUMNS = {
    "issue_d": "issue_date", "loan_status": "status", "funded_amnt": "loan_amount", "int_rate": "interest_rate",
    "annual_inc": "income", "dti": "debt_to_income", "home_ownership": "home",
    "purpose": "purpose", "earliest_cr_line": "first_credit_date", "inq_last_6mths": "credit_checks_6m",
    "acc_open_past_24mths": "new_accounts_24m", "revol_util": "credit_limit_used",
    "delinq_2yrs": "late_payments_2y", "total_pymnt": "total_paid",
    "total_rec_prncp": "principal_paid", "recoveries": "recovered", "collection_recovery_fee": "collection_fee",
}

years = [next(iter(pyreadr.read_r(f"{sys.argv[1]}/LendingClubData_{y}.rda").values())) for y in (2012, 2013, 2014)]
df = pd.concat(years)
df["issue_d"] = pd.to_datetime(df["issue_d"])

# 36-month loans given by June 2014 had all ended by the snapshot, so every result is known.
df = df[df["term"].astype(str).str.contains("36") & (df["issue_d"] < "2014-07-01")]
df = df[df["loan_status"].isin(["Fully Paid", "Charged Off"])][list(COLUMNS)].rename(columns=COLUMNS)
df = df.sort_values("issue_date", kind="stable")
df.to_csv("data/loans.csv.gz", index=False)
print(f"{len(df):,} loans saved")
