#!/usr/bin/env python3

# Simple Console Budget Tracker
# ------------------------------
# Option 1 of Valutics Assignment
# Features: Add, list, filter, summary, save/load
# Author: Your Name

import csv
import os

DATA_FILE = "transactions.txt"


class Transaction:
    """A single transaction (income or expense)."""

    def __init__(self, t_type, amount, category, notes=""):
        self.type = t_type.strip().lower()
        if self.type not in ("income", "expense"):
            raise ValueError("Type must be income or expense")

        try:
            self.amount = round(float(amount), 2)
        except ValueError:
            raise ValueError("Amount must be a number")

        if self.amount <= 0:
            raise ValueError("Amount must be positive")

        self.category = category.strip()
        if not self.category:
            raise ValueError("Category is required")

        self.notes = (notes or "").strip()

    def to_row(self):
        return [self.type, f"{self.amount:.2f}", self.category, self.notes]

    @staticmethod
    def from_row(row):
        if len(row) < 3:
            raise ValueError("Bad row data")
        t_type = row[0]
        amount = row[1]
        category = row[2]
        notes = row[3] if len(row) > 3 else ""
        return Transaction(t_type, amount, category, notes)


class BudgetTracker:
    """Handles all operations on transactions."""

    def __init__(self, file_name=DATA_FILE):
        self.file_name = file_name
        self.transactions = []
        if not os.path.exists(file_name):
            with open(file_name, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["type", "amount", "category", "notes"])
        self.load()

    def load(self):
        self.transactions = []
        try:
            with open(self.file_name, newline="") as f:
                reader = csv.reader(f)
                next(reader, None)
                for row in reader:
                    if not row or all(not c.strip() for c in row):
                        continue
                    try:
                        self.transactions.append(Transaction.from_row(row))
                    except Exception:
                        continue
        except FileNotFoundError:
            with open(self.file_name, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["type", "amount", "category", "notes"])

    def save(self):
        with open(self.file_name, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["type", "amount", "category", "notes"])
            for tx in self.transactions:
                writer.writerow(tx.to_row())

    def add(self, t_type, amount, category, notes=""):
        tx = Transaction(t_type, amount, category, notes)
        self.transactions.append(tx)
        self.save()
        return tx

    def list_all(self):
        return self.transactions

    def filter(self, t_type=None, category=None):
        results = self.transactions
        if t_type:
            results = [t for t in results if t.type == t_type.lower().strip()]
        if category:
            results = [t for t in results if t.category.lower() == category.lower().strip()]
        return results

    def summary(self):
        income = sum(t.amount for t in self.transactions if t.type == "income")
        expense = sum(t.amount for t in self.transactions if t.type == "expense")
        return {
            "income": round(income, 2),
            "expense": round(expense, 2),
            "balance": round(income - expense, 2),
            "count": len(self.transactions),
        }

    def run(self):
        print("Data file:", self.file_name)
        while True:
            print("\n--- Budget Tracker ---")
            print("1) Add transaction")
            print("2) List all")
            print("3) Filter")
            print("4) Summary")
            print("5) Reload file")
            print("0) Exit")

            choice = input("Select: ").strip()
            if choice == "1":
                t_type = self._ask_type()
                amount = self._ask_float("Amount: ")
                category = input("Category: ").strip()
                notes = input("Notes (optional): ").strip()
                try:
                    self.add(t_type, amount, category, notes)
                    print("✔ Transaction added")
                except Exception as e:
                    print("Error:", e)
            elif choice == "2":
                self._print(self.transactions)
            elif choice == "3":
                t_type = input("Type (income/expense or blank): ").strip().lower() or None
                category = input("Category (or blank): ").strip() or None
                results = self.filter(t_type, category)
                self._print(results)
            elif choice == "4":
                s = self.summary()
                print(f"\nIncome : {s['income']:.2f}")
                print(f"Expense: {s['expense']:.2f}")
                print(f"Balance: {s['balance']:.2f}")
                print(f"Transactions: {s['count']}")
            elif choice == "5":
                self.load()
                print("Reloaded from file")
            elif choice == "0":
                print("Bye!")
                break
            else:
                print("Invalid choice")

    def _ask_type(self):
        while True:
            t = input("Type (income/expense): ").strip().lower()
            if t in ("income", "expense"):
                return t
            print("Try again...")

    def _ask_float(self, msg):
        while True:
            try:
                val = float(input(msg).strip())
                if val > 0:
                    return round(val, 2)
                print("Must be > 0")
            except ValueError:
                print("Enter a number")

    def _print(self, txs):
        if not txs:
            print("No transactions.")
            return
        print("\nType      Amount   Category        Notes")
        print("-" * 60)
        for t in txs:
            print(f"{t.type:<8} {t.amount:>8.2f}  {t.category:<14} {t.notes}")


if __name__ == "__main__":
    app = BudgetTracker()
    app.run()
