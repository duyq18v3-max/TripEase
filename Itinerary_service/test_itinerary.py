#!/usr/bin/env python3
"""
Test program for the Itinerary Service.
Does not import the service code — only talks over HTTP.
"""

import requests
import json

BASE = "http://127.0.0.1:8005"


def show(label, r):
    print(f"\n=== {label} ===")
    print("Status:", r.status_code)
    print(json.dumps(r.json(), indent=2))


def main():
    print("Itinerary Service – Test Program")
    print("Make sure it is running on port 8005\n")

    # Health
    r = requests.get(f"{BASE}/health", timeout=3)
    show("Health", r)

    # Add activities
    r = requests.post(f"{BASE}/itinerary", json={
        "tripId": "europe-2027",
        "date": "2027-06-15",
        "time": "09:00",
        "title": "Visit Louvre",
        "location": "Paris",
        "notes": "Tickets online"
    }, timeout=3)
    show("Add activity 1", r)
    act1 = r.json().get("activityId")

    r = requests.post(f"{BASE}/itinerary", json={
        "tripId": "europe-2027",
        "date": "2027-06-15",
        "time": "14:00",
        "title": "Seine River Cruise",
        "location": "Paris"
    }, timeout=3)
    show("Add activity 2", r)

    r = requests.post(f"{BASE}/itinerary", json={
        "tripId": "europe-2027",
        "date": "2027-06-16",
        "time": "10:00",
        "title": "Eiffel Tower",
        "location": "Paris"
    }, timeout=3)
    show("Add activity 3", r)

    # Get itinerary
    r = requests.get(f"{BASE}/itinerary/europe-2027", timeout=3)
    show("Get itinerary", r)

    # Missing fields -> 400
    r = requests.post(f"{BASE}/itinerary", json={"tripId": "x"}, timeout=3)
    show("Missing fields (expect 400)", r)

    # Update
    if act1:
        r = requests.patch(f"{BASE}/itinerary/europe-2027/{act1}",
                           json={"time": "10:30", "title": "Louvre Museum"},
                           timeout=3)
        show("Update activity", r)

    # Empty trip
    r = requests.get(f"{BASE}/itinerary/unknown-trip", timeout=3)
    show("Unknown trip (empty list)", r)

    print("\nAll tests finished.")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect. Start the service first:")
        print("  python itinerary_service.py")
