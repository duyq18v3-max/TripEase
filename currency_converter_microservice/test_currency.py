#!/usr/bin/env python3
"""
Test program for the Currency Converter microservice.
This program programmatically requests data and receives the response.
It does NOT import or directly call the microservice code.
"""

import requests
import json

BASE_URL = "http://localhost:8003"


def test_health():
    print("=== Health Check ===")
    r = requests.get(f"{BASE_URL}/health", timeout=3)
    print(f"Status code: {r.status_code}")
    print(f"Response:    {r.json()}")
    print()


def test_currencies():
    print("=== List Supported Currencies ===")
    r = requests.get(f"{BASE_URL}/currencies", timeout=3)
    print(f"Status code: {r.status_code}")
    data = r.json()
    print(f"Received {len(data)} currencies")
    print("First 3:", data[:3])
    print()


def test_convert():
    print("=== Convert Currency ===")
    params = {
        "amount": 100,
        "from": "USD",
        "to": "EUR"
    }
    print(f"Requesting: GET /convert with {params}")
    r = requests.get(f"{BASE_URL}/convert", params=params, timeout=3)
    print(f"Status code: {r.status_code}")
    print("Response JSON:")
    print(json.dumps(r.json(), indent=2))
    print()


def test_invalid():
    print("=== Invalid Currency Code ===")
    params = {"amount": 50, "from": "USD", "to": "XYZ"}
    r = requests.get(f"{BASE_URL}/convert", params=params, timeout=3)
    print(f"Status code: {r.status_code}")
    print("Response JSON:")
    print(json.dumps(r.json(), indent=2))
    print()


if __name__ == "__main__":
    print("Currency Converter – Test Program")
    print("Make sure the microservice is running on port 5003 first!\n")

    try:
        test_health()
        test_currencies()
        test_convert()
        test_invalid()
        print("All tests finished.")
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect. Is the Currency Converter running?")
        print("Start it with:  python currency_service.py")
