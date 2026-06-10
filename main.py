import pandas as pd
import csv
from datetime import datetime
from data_entry import get_amount, get_date, get_category, get_description
import matplotlib.pyplot as plt
import os

class CSV:
    CSV_FILE = "finance_data.csv"
    COLUMNS = ["date", "amount", "category", "description"]
    FORMAT = "%d-%m-%Y"

    @classmethod
    def initialize_csv(cls):
        try:
            pd.read_csv(cls.CSV_FILE)
        except FileNotFoundError:
            df = pd.DataFrame(columns=cls.COLUMNS)
            df.to_csv(cls.CSV_FILE, index=False)
            print("File created successfully.")

    @classmethod
    def add_entry(cls, date, amount, category, description):
        new_entry = {
            "date": date,
            "amount": amount,
            "category": category,
            "description": description
        }
        with open(cls.CSV_FILE, "a", newline="") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=cls.COLUMNS)
            writer.writerow(new_entry)
            print("Entry added successfully.")

    @classmethod
    def get_transactions(cls, start_date, end_date):
        df = pd.read_csv(cls.CSV_FILE)
        df["date"] = pd.to_datetime(df["date"], format=cls.FORMAT)
        start_date = datetime.strptime(start_date, cls.FORMAT)
        end_date = datetime.strptime(end_date, cls.FORMAT)

        mask = (df["date"] >= start_date) & (df["date"] <= end_date)
        filtered_df = df.loc[mask]

        if filtered_df.empty:
            print("No transactions found in the given date range.")
        else:
            print(f"\nTransactions from {start_date.strftime(cls.FORMAT)} to {end_date.strftime(cls.FORMAT)}")
            print(filtered_df.to_string(index=False, formatters={"date": lambda x: x.strftime(cls.FORMAT)}))

        total_income = filtered_df[filtered_df["category"] == "Income"]["amount"].sum()
        total_expense = filtered_df[filtered_df["category"] == "Expense"]["amount"].sum()

        print("\n--- Summary ---")
        print(f"Total Income:   ${total_income:.2f}")
        print(f"Total Expense:  ${total_expense:.2f}")
        print(f"Net Savings:    ${total_income - total_expense:.2f}")
        if total_income > 0:
            print(f"Savings Rate:   {((total_income - total_expense) / total_income) * 100:.1f}%")

        return filtered_df

    @classmethod
    def add(cls):
        cls.initialize_csv()
        date = get_date("Enter transaction date (dd-mm-yyyy) or press Enter for today: ", allow_default=True)
        amount = get_amount()
        category = get_category()
        description = get_description()
        cls.add_entry(date, amount, category, description)


def plot_transactions(df):
    if df.empty:
        print("No data to plot.")
        return

    df = df.copy()
    df.set_index("date", inplace=True)
    df = df.sort_index()

    income_df = df[df["category"] == "Income"].resample("D")["amount"].sum()
    expense_df = df[df["category"] == "Expense"].resample("D")["amount"].sum()

    all_dates = pd.date_range(start=df.index.min(), end=df.index.max())
    income_df = income_df.reindex(all_dates, fill_value=0)
    expense_df = expense_df.reindex(all_dates, fill_value=0)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Personal Finance Analysis", fontsize=16, fontweight="bold")

    # Chart 1 - Income vs Expense over time
    axes[0, 0].plot(income_df.index, income_df.values, label="Income", color="green", linewidth=2)
    axes[0, 0].plot(expense_df.index, expense_df.values, label="Expense", color="red", linewidth=2)
    axes[0, 0].set_title("Income vs Expense Over Time")
    axes[0, 0].set_xlabel("Date")
    axes[0, 0].set_ylabel("Amount ($)")
    axes[0, 0].legend()
    axes[0, 0].grid(True, linestyle="--", alpha=0.5)

    # Chart 2 - Expense by category (bar chart)
    expense_by_desc = df[df["category"] == "Expense"].groupby("description")["amount"].sum().sort_values(ascending=False).head(8)
    axes[0, 1].bar(expense_by_desc.index, expense_by_desc.values, color="salmon")
    axes[0, 1].set_title("Top Expense Categories")
    axes[0, 1].set_xlabel("Category")
    axes[0, 1].set_ylabel("Amount ($)")
    axes[0, 1].tick_params(axis="x", rotation=45)

    # Chart 3 - Income vs Expense pie chart
    total_income = df[df["category"] == "Income"]["amount"].sum()
    total_expense = df[df["category"] == "Expense"]["amount"].sum()
    axes[1, 0].pie(
        [total_income, total_expense],
        labels=["Income", "Expense"],
        colors=["green", "red"],
        autopct="%1.1f%%",
        startangle=90
    )
    axes[1, 0].set_title("Income vs Expense Split")

    # Chart 4 - Cumulative savings over time
    net_df = income_df - expense_df
    cumulative = net_df.cumsum()
    axes[1, 1].fill_between(cumulative.index, cumulative.values, color="steelblue", alpha=0.4)
    axes[1, 1].plot(cumulative.index, cumulative.values, color="steelblue", linewidth=2)
    axes[1, 1].set_title("Cumulative Savings Over Time")
    axes[1, 1].set_xlabel("Date")
    axes[1, 1].set_ylabel("Cumulative Amount ($)")
    axes[1, 1].grid(True, linestyle="--", alpha=0.5)
    axes[1, 1].axhline(y=0, color="black", linewidth=0.8)

    plt.tight_layout()
    plt.savefig("outputs/finance_analysis.png", dpi=150)
    plt.show()
    print("Chart saved to outputs/finance_analysis.png")


def main():
    os.makedirs("outputs", exist_ok=True)
    while True:
        print("\n--- Personal Finance Tracker ---")
        print("1. Add a new transaction")
        print("2. View transactions and summary by date range")
        print("3. Exit")
        choice = input("Enter your choice (1-3): ")

        if choice == "1":
            CSV.add()
        elif choice == "2":
            start_date = get_date("Enter start date (dd-mm-yyyy): ")
            end_date = get_date("Enter end date (dd-mm-yyyy): ")
            df = CSV.get_transactions(start_date, end_date)
            if not df.empty:
                if input("\nDo you want to see charts? (y/n): ").lower() == "y":
                    plot_transactions(df)
        elif choice == "3":
            print("Exiting. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()