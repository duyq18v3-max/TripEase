#!/usr/bin/env python3
"""
Accommodation Service – Big Pool microservice for TripEase
Port: 8007

Save and retrieve lodging info (hotel, Airbnb, etc.) for a trip.
"""

from flask import Flask, request, jsonify
import uuid
from datetime import datetime

app = Flask(__name__)

# trip_id -> list of accommodations
accommodations = {}


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/accommodations", methods=["POST"])
def add_accommodation():
    """
    Add lodging for a trip.
    JSON: tripId (required), name (required), address (optional),
          checkIn (optional), checkOut (optional), notes (optional)
    """
    data = request.get_json(silent=True) or {}
    trip_id = data.get("tripId")
    name = data.get("name")

    if not trip_id or not name:
        return jsonify({"error": "Missing required fields: tripId, name"}), 400

    check_in = data.get("checkIn") or data.get("check_in")
    check_out = data.get("checkOut") or data.get("check_out")

    # Optional simple date order check
    if check_in and check_out and check_in > check_out:
        return jsonify({"error": "checkIn must be on or before checkOut"}), 400

    acc_id = str(uuid.uuid4())[:8]
    acc = {
        "accommodationId": acc_id,
        "tripId": trip_id,
        "name": name,
        "address": data.get("address", ""),
        "checkIn": check_in or "",
        "checkOut": check_out or "",
        "notes": data.get("notes", ""),
        "createdAt": datetime.utcnow().isoformat() + "Z"
    }

    if trip_id not in accommodations:
        accommodations[trip_id] = []
    accommodations[trip_id].append(acc)

    return jsonify(acc), 201


@app.route("/accommodations/<trip_id>", methods=["GET"])
def list_accommodations(trip_id):
    """Return all accommodations for a trip, sorted by check-in date."""
    items = accommodations.get(trip_id, [])
    sorted_items = sorted(items, key=lambda a: a.get("checkIn") or "")
    return jsonify({
        "tripId": trip_id,
        "count": len(sorted_items),
        "accommodations": sorted_items
    }), 200


@app.route("/accommodations/<trip_id>/<acc_id>", methods=["DELETE"])
def delete_accommodation(trip_id, acc_id):
    if trip_id not in accommodations:
        return jsonify({"error": "Trip not found"}), 404
    before = len(accommodations[trip_id])
    accommodations[trip_id] = [
        a for a in accommodations[trip_id] if a["accommodationId"] != acc_id
    ]
    if len(accommodations[trip_id]) == before:
        return jsonify({"error": "Accommodation not found"}), 404
    return jsonify({"message": "Deleted", "accommodationId": acc_id}), 200


if __name__ == "__main__":
    print("Accommodation Service running on http://127.0.0.1:8007")
    app.run(host="127.0.0.1", port=8007, debug=False)
