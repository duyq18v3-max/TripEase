#!/usr/bin/env python3
"""
Itinerary Service Microservice
For TripEase – Personal Travel Planner
Port: 8005

Lets clients add activities to a trip day and retrieve the full itinerary.
"""

from flask import Flask, request, jsonify
import uuid
from datetime import datetime

app = Flask(__name__)

# In-memory store: trip_id -> list of activities
# Each activity: { activityId, tripId, date, time, title, location, notes }
itineraries = {}


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/itinerary", methods=["POST"])
def add_activity():
    """
    Add an activity to a trip's itinerary.
    Body JSON: tripId (required), date (YYYY-MM-DD, required),
               title (required), time (optional), location (optional), notes (optional)
    """
    data = request.get_json(silent=True) or {}

    trip_id = data.get("tripId")
    date = data.get("date")
    title = data.get("title")

    if not trip_id or not date or not title:
        return jsonify({
            "error": "Missing required fields: tripId, date, title"
        }), 400

    activity_id = str(uuid.uuid4())[:8]
    activity = {
        "activityId": activity_id,
        "tripId": trip_id,
        "date": date,
        "time": data.get("time", ""),
        "title": title,
        "location": data.get("location", ""),
        "notes": data.get("notes", ""),
        "createdAt": datetime.utcnow().isoformat() + "Z"
    }

    if trip_id not in itineraries:
        itineraries[trip_id] = []
    itineraries[trip_id].append(activity)

    return jsonify(activity), 201


@app.route("/itinerary/<trip_id>", methods=["GET"])
def get_itinerary(trip_id):
    """
    Get all activities for a trip, sorted by date then time.
    """
    activities = itineraries.get(trip_id, [])
    # Sort by date, then time
    sorted_acts = sorted(
        activities,
        key=lambda a: (a.get("date", ""), a.get("time", ""))
    )
    return jsonify({
        "tripId": trip_id,
        "count": len(sorted_acts),
        "activities": sorted_acts
    }), 200


@app.route("/itinerary/<trip_id>/<activity_id>", methods=["DELETE"])
def delete_activity(trip_id, activity_id):
    """Remove one activity from a trip itinerary."""
    if trip_id not in itineraries:
        return jsonify({"error": "Trip not found"}), 404

    before = len(itineraries[trip_id])
    itineraries[trip_id] = [
        a for a in itineraries[trip_id] if a["activityId"] != activity_id
    ]
    if len(itineraries[trip_id]) == before:
        return jsonify({"error": "Activity not found"}), 404

    return jsonify({"message": "Activity deleted", "activityId": activity_id}), 200


@app.route("/itinerary/<trip_id>/<activity_id>", methods=["PATCH"])
def update_activity(trip_id, activity_id):
    """Update fields on an existing activity."""
    if trip_id not in itineraries:
        return jsonify({"error": "Trip not found"}), 404

    data = request.get_json(silent=True) or {}
    for activity in itineraries[trip_id]:
        if activity["activityId"] == activity_id:
            for field in ("date", "time", "title", "location", "notes"):
                if field in data:
                    activity[field] = data[field]
            return jsonify(activity), 200

    return jsonify({"error": "Activity not found"}), 404


if __name__ == "__main__":
    print("Itinerary Service running on http://127.0.0.1:8005")
    app.run(host="127.0.0.1", port=8005, debug=False)
