#!/usr/bin/env python3
"""
Trip Expense Service
For TripEase – Personal Travel Planner
Port: 8006

Record expenses for a trip and get totals / breakdowns.
"""

from flask import Flask, request, jsonify
import uuid
from datetime import datetime

app = Flask(__name__)

# trip_id -> list of expenses
expenses = {}


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/expenses", methods=["POST"])
def add_expense():
    """
    Add an expense.
    JSON body: tripId (required), amount (required), description (required),
               category (optional), date (optional YYYY-MM-DD)
    """
    data = request.get_json(silent=True) or {}
    trip_id = data.get("tripId")
    amount = data.get("amount")
    description = data.get("description")

    if not trip_id or amount is None or not description:
        return jsonify({
            "error": "Missing required fields: tripId, amount, description"
        }), 400

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "amount must be a positive number"}), 400

    expense_id = str(uuid.uuid4())[:8]
    expense = {
        "expenseId": expense_id,
        "tripId": trip_id,
        "amount": amount,
        "description": description,
        "category": data.get("category", "other"),
        "date": data.get("date", datetime.utcnow().strftime("%Y-%m-%d")),
        "createdAt": datetime.utcnow().isoformat() + "Z"
    }

    if trip_id not in expenses:
        expenses[trip_id] = []
    expenses[trip_id].append(expense)

    return jsonify(expense), 201


@app.route("/expenses/<trip_id>", methods=["GET"])
def list_expenses(trip_id):
    """Return all expenses for a trip."""
    items = expenses.get(trip_id, [])
    return jsonify({
        "tripId": trip_id,
        "count": len(items),
        "expenses": items
    }), 200


@app.route("/expenses/<trip_id>/total", methods=["GET"])
def total_expenses(trip_id):
    """
    Return total spent for a trip.
    Optional query: category=food (filter by category)
    """
    items = expenses.get(trip_id, [])
    category = request.args.get("category")
    if category:
        items = [e for e in items if e.get("category") == category]

    total = round(sum(e["amount"] for e in items), 2)
    by_category = {}
    for e in expenses.get(trip_id, []):
        cat = e.get("category", "other")
        by_category[cat] = round(by_category.get(cat, 0) + e["amount"], 2)

    return jsonify({
        "tripId": trip_id,
        "total": total,
        "filteredByCategory": category,
        "byCategory": by_category,
        "count": len(items)
    }), 200


@app.route("/expenses/<trip_id>/<expense_id>", methods=["DELETE"])
def delete_expense(trip_id, expense_id):
    if trip_id not in expenses:
        return jsonify({"error": "Trip not found"}), 404
    before = len(expenses[trip_id])
    expenses[trip_id] = [e for e in expenses[trip_id] if e["expenseId"] != expense_id]
    if len(expenses[trip_id]) == before:
        return jsonify({"error": "Expense not found"}), 404
    return jsonify({"message": "Expense deleted", "expenseId": expense_id}), 200


if __name__ == "__main__":
    print("Trip Expense Service running on http://127.0.0.1:8006")
    app.run(host="127.0.0.1", port=8006, debug=False)
