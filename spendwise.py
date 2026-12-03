"""
SpendWise - Personal Expense and Budget Analyzer (Milestone 1 prototype)

Records income and expenses in CSV, creates monthly summaries, and checks
category budgets with rule-based alerts.
"""
import csv
from datetime import date, datetime

TRANSACTION_FILE = "transactions.csv"
BUDGET_FILE = "budgets.csv"
CATEGORIES = ["Food", "Travel", "Shopping", "Study", "Entertainment", "Other"]


def load_transactions():
    transactions = []
    try:
        with open(TRANSACTION_FILE, newline="") as f:
            for row in csv.DictReader(f):
                row["amount"] = float(row["amount"])
                transactions.append(row)
    except FileNotFoundError:
        print("No transactions yet - we will start fresh!")
    return transactions


def load_budgets():
    budgets = {}
    try:
        with open(BUDGET_FILE, newline="") as f:
            for row in csv.DictReader(f):
                budgets[row["category"]] = float(row["monthly_budget"])
    except FileNotFoundError:
        print("No budget file found, so budget checking is off.")
    return budgets


def save_transaction(t):
    with open(TRANSACTION_FILE, "a", newline="") as f:
        csv.writer(f).writerow([t["date"], t["type"], t["category"], t["amount"], t["note"]])


def ask_amount():
    while True:
        try:
            amount = float(input("Amount (Rs.): "))
            if amount > 0:
                return amount
            print("  Amount must be more than zero.")
        except ValueError:
            print("  Oops, please type a number like 250 or 99.5")


def ask_category():
    for i, name in enumerate(CATEGORIES, start=1):
        print(f"  {i}. {name}")
    while True:
        choice = input("Pick a category number: ")
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            return CATEGORIES[int(choice) - 1]
        print(f"  Please choose a number from 1 to {len(CATEGORIES)}.")


def ask_month():
    this_month = date.today().strftime("%Y-%m")
    while True:
        text = input(f"Month (YYYY-MM) or press Enter for {this_month}: ").strip()
        if text == "":
            return this_month
        try:
            datetime.strptime(text, "%Y-%m")
            return text
        except ValueError:
            print("  Please use the format YYYY-MM, for example 2026-10.")


def monthly_report(transactions, month):
    income = spent = 0
    by_category = {}
    for t in transactions:
        if not t["date"].startswith(month):
            continue
        if t["type"] == "income":
            income += t["amount"]
        else:
            spent += t["amount"]
            by_category[t["category"]] = by_category.get(t["category"], 0) + t["amount"]
    return income, spent, by_category


def budget_message(category, spent, budget):
    if budget <= 0:
        return "No budget set."
    percent = spent / budget * 100
    if percent > 100:
        return f"OVER by Rs.{spent - budget:.0f} - try to cut down {category} spending."
    if percent >= 80:
        return f"Careful! {percent:.0f}% used, only Rs.{budget - spent:.0f} left."
    return f"On track ({percent:.0f}% used)."


def add_entry(transactions, kind):
    if kind == "income":
        category = "Pocket Money"
        print("Great, let's record your income.")
    else:
        print("Let's record an expense.")
        category = ask_category()
    t = {"date": date.today().isoformat(), "type": kind, "category": category,
         "amount": ask_amount(), "note": input("Short note (optional): ").strip()}
    transactions.append(t)
    save_transaction(t)
    print("Saved!")


def show_summary(transactions):
    month = ask_month()
    income, spent, by_category = monthly_report(transactions, month)
    if income == 0 and spent == 0:
        print("Nothing recorded for that month yet.")
        return
    print(f"\n----- Summary for {month} -----")
    print(f"Income : Rs.{income:.0f}")
    print(f"Spent  : Rs.{spent:.0f}")
    print(f"Saved  : Rs.{income - spent:.0f}")
    if by_category:
        top = max(by_category, key=by_category.get)
        print(f"\nBiggest spending: {top} (Rs.{by_category[top]:.0f})")
        print("\nWhere your money went:")
        for name, amount in sorted(by_category.items(), key=lambda x: x[1], reverse=True):
            share = amount / spent * 100 if spent else 0
            print(f"  {name:<14} Rs.{amount:>6.0f}  ({share:.0f}%)")
    if spent > income:
        print("\nHeads up: you spent more than you earned this month.")


def show_budget_check(transactions, budgets):
    month = ask_month()
    _, _, by_category = monthly_report(transactions, month)
    print(f"\n----- Budget check for {month} -----")
    for category, budget in budgets.items():
        used = by_category.get(category, 0)
        print(f"{category:<14} Rs.{used:>5.0f} / Rs.{budget:.0f}   {budget_message(category, used, budget)}")


def main():
    transactions = load_transactions()
    budgets = load_budgets()
    print("Welcome to SpendWise - let's keep an eye on your money!")
    while True:
        print("\n1. Add income\n2. Add expense\n3. Monthly summary\n4. Budget check\n5. Exit")
        choice = input("What would you like to do? ").strip()
        if choice == "1":
            add_entry(transactions, "income")
        elif choice == "2":
            add_entry(transactions, "expense")
        elif choice == "3":
            show_summary(transactions)
        elif choice == "4":
            show_budget_check(transactions, budgets)
        elif choice == "5":
            print("Bye! Spend wisely.")
            break
        else:
            print("Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
