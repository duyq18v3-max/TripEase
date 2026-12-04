#!/usr/bin/env python3
"""Test program for Trip Expense Service. HTTP only — no direct imports."""

import requests
import json

BASE = "http://127.0.0.1:8006"


def show(label, r):
    print(f"\n=== {label} ===")
    print("Status:", r.status_code)
    try:
        print(json.dumps(r.json(), indent=2))
    except Exception:
        print(r.text)


def main():
    print("Trip Expense Service – Test Program")
    print("Start the service on port 8006 first.\n")

    r = requests.get(f"{BASE}/health", timeout=3)
    show("Health", r)

    r = requests.post(f"{BASE}/expenses", json={
        "tripId": "europe-2027",
        "amount": 45.50,
        "description": "Museum tickets",
        "category": "activities",
        "date": "2027-06-15"
    }, timeout=3)
    show("Add expense 1", r)
    eid = r.json().get("expenseId")

    r = requests.post(f"{BASE}/expenses", json={
        "tripId": "europe-2027",
        "amount": 28.00,
        "description": "Lunch",
        "category": "food"
    }, timeout=3)
    show("Add expense 2", r)

    r = requests.post(f"{BASE}/expenses", json={
        "tripId": "europe-2027",
        "amount": 60.00,
        "description": "Train tickets",
        "category": "transport"
    }, timeout=3)
    show("Add expense 3", r)

    r = requests.get(f"{BASE}/expenses/europe-2027", timeout=3)
    show("List expenses", r)

    r = requests.get(f"{BASE}/expenses/europe-2027/total", timeout=3)
    show("Total + by category", r)

    r = requests.get(f"{BASE}/expenses/europe-2027/total", params={"category": "food"}, timeout=3)
    show("Total filtered by food", r)

    r = requests.post(f"{BASE}/expenses", json={"tripId": "x"}, timeout=3)
    show("Missing fields (expect 400)", r)

    if eid:
        r = requests.delete(f"{BASE}/expenses/europe-2027/{eid}", timeout=3)
        show("Delete expense", r)

    print("\nAll tests finished.")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect. Run: python expense_service.py")
