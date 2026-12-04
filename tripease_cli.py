#!/usr/bin/env python3
"""
TripEase – Personal Travel Planner (CLI UI)
Main Program for Milestone #3

Talks to microservices over HTTP only (no imports of their code).
  Small Pool:  Currency Converter  :8003
  Big Pool:    Itinerary           :8005
               Expense             :8006
               Accommodation       :8007
"""

import requests
import json

CURRENCY_URL = "http://127.0.0.1:8003"
ITINERARY_URL = "http://127.0.0.1:8005"
EXPENSE_URL = "http://127.0.0.1:8006"
ACCOMMODATION_URL = "http://127.0.0.1:8007"

# Local trip list (Main Program state)
trips = []


def safe_get(url, params=None):
    try:
        r = requests.get(url, params=params, timeout=4)
        return r.status_code, r.json() if r.content else {}
    except requests.exceptions.ConnectionError:
        return None, {"error": f"Cannot connect to {url}. Is the service running?"}
    except Exception as e:
        return None, {"error": str(e)}


def safe_post(url, data=None):
    try:
        r = requests.post(url, json=data, timeout=4)
        return r.status_code, r.json() if r.content else {}
    except requests.exceptions.ConnectionError:
        return None, {"error": f"Cannot connect to {url}. Is the service running?"}
    except Exception as e:
        return None, {"error": str(e)}


def banner():
    print("\n" + "=" * 58)
    print("  TripEase – Personal Travel Planner")
    print("  Main Program  |  microservices over HTTP only")
    print("=" * 58)


def check_services():
    print("\nService status:")
    for name, url in [
        ("Currency Converter (Small Pool)", f"{CURRENCY_URL}/health"),
        ("Itinerary (Big Pool)", f"{ITINERARY_URL}/health"),
        ("Expense (Big Pool)", f"{EXPENSE_URL}/health"),
        ("Accommodation (Big Pool)", f"{ACCOMMODATION_URL}/health"),
    ]:
        code, _ = safe_get(url)
        print(f"  {'✓ UP' if code == 200 else '✗ DOWN'}  {name}")
    print()


# ----- Local trip features -----
def view_trips():
    print("\n--- My Trips ---")
    if not trips:
        print("No trips yet. Create one first.")
        return
    for i, t in enumerate(trips, 1):
        print(f"  {i}. {t['name']}  ({t.get('start', '?')} → {t.get('end', '?')})")
        if t.get("destinations"):
            print(f"      Destinations: {', '.join(t['destinations'])}")


def create_trip():
    print("\n--- Create Trip ---")
    name = input("Trip name: ").strip()
    if not name:
        print("Cancelled.")
        return
    start = input("Start date (YYYY-MM-DD): ").strip()
    end = input("End date (YYYY-MM-DD): ").strip()
    trip_id = name.lower().replace(" ", "-")
    trips.append({
        "id": trip_id,
        "name": name,
        "start": start,
        "end": end,
        "destinations": []
    })
    print(f"Created trip '{name}' (id: {trip_id})")


def add_destination():
    view_trips()
    if not trips:
        return
    try:
        idx = int(input("Trip number: ")) - 1
        dest = input("Destination city: ").strip()
        if dest:
            trips[idx]["destinations"].append(dest)
            print(f"Added '{dest}'.")
    except (ValueError, IndexError):
        print("Invalid choice.")


def pick_trip_id():
    view_trips()
    if not trips:
        return None
    try:
        idx = int(input("Trip number: ")) - 1
        return trips[idx]["id"]
    except (ValueError, IndexError):
        print("Invalid choice.")
        return None


# ----- Small Pool: Currency -----
def currency_convert():
    print("\n--- Currency Converter (Small Pool :8003) ---")
    try:
        amount = float(input("Amount: ").strip())
    except ValueError:
        print("Invalid amount.")
        return
    frm = input("From currency (e.g. USD): ").strip().upper() or "USD"
    to = input("To currency (e.g. EUR): ").strip().upper() or "EUR"

    print(f"\nRequest: GET {CURRENCY_URL}/convert?amount={amount}&from_currency={frm}&to_currency={to}")
    code, data = safe_get(f"{CURRENCY_URL}/convert", {
        "amount": amount, "from_currency": frm, "to_currency": to
    })
    print(f"Status: {code}")
    if code == 200:
        print(f"Response: {amount} {data.get('fromCurrency')} = "
              f"{data.get('convertedAmount')} {data.get('toCurrency')} "
              f"(rate {data.get('exchangeRate')})")
    else:
        print("Response:", data)


# ----- Big Pool: Itinerary -----
def add_activity():
    print("\n--- Add Activity (Itinerary Big Pool :8005) ---")
    trip_id = pick_trip_id()
    if not trip_id:
        return
    date = input("Date (YYYY-MM-DD): ").strip()
    title = input("Activity title: ").strip()
    if not date or not title:
        print("Date and title required.")
        return
    time = input("Time (optional HH:MM): ").strip()
    location = input("Location (optional): ").strip()

    body = {"tripId": trip_id, "date": date, "title": title}
    if time:
        body["time"] = time
    if location:
        body["location"] = location

    print(f"\nRequest: POST {ITINERARY_URL}/itinerary")
    print("Body:", json.dumps(body))
    code, data = safe_post(f"{ITINERARY_URL}/itinerary", body)
    print(f"Status: {code}")
    print("Response:", json.dumps(data, indent=2) if isinstance(data, dict) else data)


def view_itinerary():
    print("\n--- View Itinerary (Itinerary Big Pool :8005) ---")
    trip_id = pick_trip_id()
    if not trip_id:
        return
    print(f"\nRequest: GET {ITINERARY_URL}/itinerary/{trip_id}")
    code, data = safe_get(f"{ITINERARY_URL}/itinerary/{trip_id}")
    print(f"Status: {code}")
    if code == 200:
        print(f"Activities: {data.get('count', 0)}")
        for a in data.get("activities", []):
            print(f"  - {a.get('date')} {a.get('time', '')}  {a.get('title')}  ({a.get('location', '')})")
    else:
        print("Response:", data)


# ----- Big Pool: Expense -----
def add_expense():
    print("\n--- Log Expense (Expense Big Pool :8006) ---")
    trip_id = pick_trip_id()
    if not trip_id:
        return
    try:
        amount = float(input("Amount: ").strip())
    except ValueError:
        print("Invalid amount.")
        return
    desc = input("Description: ").strip() or "expense"
    category = input("Category (food/transport/activities/other): ").strip() or "other"

    body = {"tripId": trip_id, "amount": amount, "description": desc, "category": category}
    print(f"\nRequest: POST {EXPENSE_URL}/expenses")
    print("Body:", json.dumps(body))
    code, data = safe_post(f"{EXPENSE_URL}/expenses", body)
    print(f"Status: {code}")
    print("Response:", json.dumps(data, indent=2) if isinstance(data, dict) else data)


def view_expense_total():
    print("\n--- Expense Total (Expense Big Pool :8006) ---")
    trip_id = pick_trip_id()
    if not trip_id:
        return
    print(f"\nRequest: GET {EXPENSE_URL}/expenses/{trip_id}/total")
    code, data = safe_get(f"{EXPENSE_URL}/expenses/{trip_id}/total")
    print(f"Status: {code}")
    if code == 200:
        print(f"Total: {data.get('total')}")
        print("By category:", data.get("byCategory"))
    else:
        print("Response:", data)


# ----- Big Pool: Accommodation -----
def add_accommodation():
    print("\n--- Add Accommodation (Accommodation Big Pool :8007) ---")
    trip_id = pick_trip_id()
    if not trip_id:
        return
    name = input("Lodging name: ").strip()
    if not name:
        print("Name required.")
        return
    address = input("Address (optional): ").strip()
    check_in = input("Check-in (YYYY-MM-DD): ").strip()
    check_out = input("Check-out (YYYY-MM-DD): ").strip()

    body = {"tripId": trip_id, "name": name}
    if address:
        body["address"] = address
    if check_in:
        body["checkIn"] = check_in
    if check_out:
        body["checkOut"] = check_out

    print(f"\nRequest: POST {ACCOMMODATION_URL}/accommodations")
    print("Body:", json.dumps(body))
    code, data = safe_post(f"{ACCOMMODATION_URL}/accommodations", body)
    print(f"Status: {code}")
    print("Response:", json.dumps(data, indent=2) if isinstance(data, dict) else data)


def view_accommodations():
    print("\n--- View Accommodations (Accommodation Big Pool :8007) ---")
    trip_id = pick_trip_id()
    if not trip_id:
        return
    print(f"\nRequest: GET {ACCOMMODATION_URL}/accommodations/{trip_id}")
    code, data = safe_get(f"{ACCOMMODATION_URL}/accommodations/{trip_id}")
    print(f"Status: {code}")
    if code == 200:
        for a in data.get("accommodations", []):
            print(f"  - {a.get('name')}  {a.get('checkIn')} → {a.get('checkOut')}")
            if a.get("address"):
                print(f"    {a.get('address')}")
    else:
        print("Response:", data)


def main_menu():
    while True:
        print("\n--- Menu ---")
        print("  1. View trips")
        print("  2. Create trip")
        print("  3. Add destination")
        print("  4. Convert currency          ← Small Pool (Currency :8003)")
        print("  5. Add itinerary activity    ← Big Pool (Itinerary :8005)")
        print("  6. View itinerary            ← Big Pool (Itinerary :8005)")
        print("  7. Log expense               ← Big Pool (Expense :8006)")
        print("  8. View expense total        ← Big Pool (Expense :8006)")
        print("  9. Add accommodation         ← Big Pool (Accommodation :8007)")
        print(" 10. View accommodations       ← Big Pool (Accommodation :8007)")
        print(" 11. Check service status")
        print("  0. Exit")
        choice = input("Choose: ").strip()

        actions = {
            "1": view_trips,
            "2": create_trip,
            "3": add_destination,
            "4": currency_convert,
            "5": add_activity,
            "6": view_itinerary,
            "7": add_expense,
            "8": view_expense_total,
            "9": add_accommodation,
            "10": view_accommodations,
            "11": check_services,
        }
        if choice == "0":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid option.")


if __name__ == "__main__":
    banner()
    check_services()
    main_menu()
