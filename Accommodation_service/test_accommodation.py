
"""
Test Program for Accommodation Management Microservice
TripEase - Personal Travel Planner
"""

import requests
import json
import uuid

BASE_URL = "http://127.0.0.1:8007"
TRIP_ID = f"test-trip-{uuid.uuid4().hex[:8]}"


def display_response(response):
    print("Status Code:", response.status_code)
    print("Response:")
    print(json.dumps(response.json(), indent=4))


def test_accommodation():

    # Test 1: Health Check
    print("\n========== TEST 1: Health Check ==========")

    response = requests.get(
        f"{BASE_URL}/health",
        timeout=5
    )

    display_response(response)

    assert response.status_code == 200
    assert response.json()["status"] == "ok"

    print("TEST 1 PASSED")


    # Test 2: Add Accommodation
    print("\n========== TEST 2: Add Accommodation ==========")

    accommodation = {
        "tripId": TRIP_ID,
        "name": "Tokyo Hotel",
        "address": "Tokyo, Japan",
        "checkIn": "2026-12-20",
        "checkOut": "2026-12-25",
        "notes": "Reservation confirmed"
    }

    print("Request:")
    print(json.dumps(accommodation, indent=4))

    response = requests.post(
        f"{BASE_URL}/accommodations",
        json=accommodation,
        timeout=5
    )

    display_response(response)

    assert response.status_code == 201

    result = response.json()
    accommodation_id = result["accommodationId"]

    assert result["name"] == "Tokyo Hotel"
    assert result["tripId"] == TRIP_ID

    print("TEST 2 PASSED")


    # Test 3: Retrieve Accommodations
    print("\n========== TEST 3: Retrieve Accommodations ==========")

    response = requests.get(
        f"{BASE_URL}/accommodations/{TRIP_ID}",
        timeout=5
    )

    display_response(response)

    assert response.status_code == 200
    assert response.json()["count"] == 1

    records = response.json()["accommodations"]

    assert records[0]["accommodationId"] == accommodation_id
    assert records[0]["name"] == "Tokyo Hotel"

    print("TEST 3 PASSED")


    # Test 4: Missing Required Information
    print("\n========== TEST 4: Invalid Request ==========")

    invalid_data = {
        "tripId": TRIP_ID
    }

    response = requests.post(
        f"{BASE_URL}/accommodations",
        json=invalid_data,
        timeout=5
    )

    display_response(response)

    assert response.status_code == 400

    print("TEST 4 PASSED")


    # Test 5: Delete Accommodation
    print("\n========== TEST 5: Delete Accommodation ==========")

    response = requests.delete(
        f"{BASE_URL}/accommodations/"
        f"{TRIP_ID}/{accommodation_id}",
        timeout=5
    )

    display_response(response)

    assert response.status_code == 200

    print("TEST 5 PASSED")


    # Test 6: Verify Accommodation Was Deleted
    print("\n========== TEST 6: Verify Deletion ==========")

    response = requests.get(
        f"{BASE_URL}/accommodations/{TRIP_ID}",
        timeout=5
    )

    display_response(response)

    assert response.status_code == 200
    assert response.json()["count"] == 0
    assert response.json()["accommodations"] == []

    print("TEST 6 PASSED")


    # Test 7: Delete Nonexistent Accommodation
    print("\n========== TEST 7: Nonexistent Accommodation ==========")

    response = requests.delete(
        f"{BASE_URL}/accommodations/"
        f"{TRIP_ID}/{accommodation_id}",
        timeout=5
    )

    display_response(response)

    assert response.status_code == 404

    print("TEST 7 PASSED")


    print("\n========================================")
    print("ALL 7 ACCOMMODATION TESTS PASSED")
    print("========================================")


if __name__ == "__main__":
    try:
        test_accommodation()

    except requests.exceptions.ConnectionError:
        print("ERROR: Accommodation service is not running.")
        print("Start accommodation_service.py first.")
        raise SystemExit(1)

    except requests.exceptions.RequestException as error:
        print(f"REQUEST FAILED: {error}")
        raise SystemExit(1)

    except AssertionError:
        print("TEST FAILED: Unexpected response.")
        raise SystemExit(1)
