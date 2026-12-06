"""
ISM2411 Capstone — Small Business Loan Analysis
Author: Casey Norton
Date:   2026-12-06

Business Questions:
  1. What industries default the most on their loans.
  2. What industries have the highest return.
  3. Does a higher interest rate mean more defaults or more profit.

AI Disclosure: I used Claude to help debug this script when the code was not working and to help explain the reasons why my code was not working. 


"""

import pandas as pd
import matplotlib.pyplot as plt

#1. LOAD 
DATA_FILE = "data/capstone_finance.csv"
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

#2. CLEAN 

# Standardize column names
# Reason - lowercase and underscores are easier to type
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Fix money columns: take out $ and , and make them numbers
# Reason - they were text so I couldn't add them up
for col in ["loan_amount", "profit"]:
    df[col] = df[col].str.replace("$", "", regex=False)
    df[col] = df[col].str.replace(",", "", regex=False).astype(float)

# Fix industry names
# Reason - there were way more than 8 industries because of capitals, spaces, and typos in the names 
df["industry"] = df["industry"].str.strip().str.title()
df["industry"] = df["industry"].replace({
    "Resturants": "Restaurants",
    "Constrction": "Construction"
})
print(df["industry"].value_counts())   # only 8 now

# Fix dates
# Reason - dates were in different formats and some said unknown or TBD
df["application_date"] = pd.to_datetime(
    df["application_date"], format="mixed", errors="coerce"
)

# Negative loan amounts
# Reason - loans shouldnt be less than 0 so I  just made those blank
# I kept negative profits as that is a real loss 
df.loc[df["loan_amount"] < 0, "loan_amount"] = float("nan")

# Impossible values
# Reason - 9999 employees is a unusual number and 0 employees doesn't really make sense
df["employees"] = df["employees"].replace(9999, float("nan"))
df["employees"] = df["employees"].replace(0, float("nan"))

# Missing region
# Reason - I didn't want to delete the rows so I labeled them Unknown
df["region"] = df["region"].fillna("Unknown")

# Missing credit score
# Reason - only a few were missing so I just used the median
df["credit_score"] = df["credit_score"].fillna(df["credit_score"].median())

# Remove duplicates
# Reason - the same loans showed up a few times 
df = df.drop_duplicates()
print("Clean shape:", df.shape)

#3. DERIVED COLUMNS
#1 if the loan defaulted, 0 if not
df["is_default"] = (df["loan_status"] == "Default").astype(int)

# put interest rates into groups
df["rate_group"] = pd.cut(
    df["interest_rate"],
    bins=[0, 8, 10, 12, 14, 20],
    labels=["Under 8%", "8-10%", "10-12%", "12-14%", "Over 14%"]
)

#4. DESCRIPTIVE SUMMARY
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nLoan status counts:")
print(df["loan_status"].value_counts())


# 5. BUSINESS QUESTION 1 
# Which industries default on their loans the most?
default_by_industry = df.groupby("industry")["is_default"].mean() * 100
default_by_industry = default_by_industry.sort_values(ascending=False)
print(default_by_industry)

plt.bar(default_by_industry.index, default_by_industry.values)
plt.title("Default Rate by Industry")
plt.xlabel("Industry")
plt.ylabel("Default Rate (%)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("q1_chart.png")
plt.show()

# Finding: Restaurants had the highest default rate and Healthcare had the lowest.

# 6. BUSINESS QUESTION 2 
# Which industries have the highest return?
# Return = total profit divided by total money loaned out
# Reason - this is fairer than total profit because some industries have more loans
total_profit = df.groupby("industry")["profit"].sum()
total_loaned = df.groupby("industry")["loan_amount"].sum()
return_by_industry = (total_profit / total_loaned * 100).sort_values(ascending=False)
print(return_by_industry)

plt.bar(return_by_industry.index, return_by_industry.values)
plt.title("Return on Loans by Industry")
plt.xlabel("Industry")
plt.ylabel("Return (% of money loaned)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("q2_chart.png")
plt.show()


# Finding: Technology had the highest return and Restaurants had the lowest.
# A negative number means the industry lost money overall.

# 7. BUSINESS QUESTION 3 
# Does a higher interest rate lead to more defaults or more profit?
default_by_rate = df.groupby("rate_group", observed=True)["is_default"].mean() * 100
profit_by_rate = df.groupby("rate_group", observed=True)["profit"].mean()
print(default_by_rate)
print(profit_by_rate)

# chart 1: default rate
plt.bar(default_by_rate.index.astype(str), default_by_rate.values)
plt.title("Default Rate by Interest Rate Group")
plt.xlabel("Interest Rate Group")
plt.ylabel("Default Rate (%)")
plt.savefig("q3_default_chart.png")
plt.show()

# chart 2: average profit
plt.bar(profit_by_rate.index.astype(str), profit_by_rate.values)
plt.title("Average Profit by Interest Rate Group")
plt.xlabel("Interest Rate Group")
plt.ylabel("Average Profit ($)")
plt.savefig("q3_profit_chart.png")
plt.show()

# Finding: higher interest rates meant more defaults and less profit,
# so charging a higher rate did not pay off.

# 8. SAVE CLEAN DATA 
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")