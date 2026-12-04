
#!/usr/bin/env python3
"""
Currency Converter Microservice
For TripEase - Personal Travel Planner
Communication pipe: REST API (HTTP + JSON)
Port: 8003
"""

from flask import Flask, request, jsonify
import math

app = Flask(__name__)


# Fixed exchange rates relative to USD
RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 149.2,
    "CAD": 1.36,
    "AUD": 1.52,
    "CHF": 0.88,
    "CNY": 7.24,
    "INR": 83.5,
    "MXN": 17.1,
}


# Supported currency names
CURRENCY_NAMES = {
    "USD": "US Dollar",
    "EUR": "Euro",
    "GBP": "British Pound",
    "JPY": "Japanese Yen",
    "CAD": "Canadian Dollar",
    "AUD": "Australian Dollar",
    "CHF": "Swiss Franc",
    "CNY": "Chinese Yuan",
    "INR": "Indian Rupee",
    "MXN": "Mexican Peso",
}


def get_rate(from_cur: str, to_cur: str):
    """Calculate the exchange rate between two currencies."""

    from_cur = from_cur.upper()
    to_cur = to_cur.upper()

    if from_cur not in RATES or to_cur not in RATES:
        return None

    return RATES[to_cur] / RATES[from_cur]


def display_supported_currencies():
    """Display supported currencies in the terminal."""

    print("\nSupported Currencies:")
    print("-" * 50)
    print(f"{'Code':<8}{'Currency Name':<25}{'Rate per USD':>17}")
    print("-" * 50)

    for code, rate in sorted(RATES.items()):
        name = CURRENCY_NAMES.get(code, code)
        print(f"{code:<8}{name:<25}{rate:>17}")

    print("-" * 50)
    print(f"Total supported currencies: {len(RATES)}")


@app.route("/health", methods=["GET"])
def health():
    """Check whether the microservice is running."""

    return jsonify({"status": "ok"}), 200


@app.route("/currencies", methods=["GET"])
def list_currencies():
    """Return all supported currencies."""

    result = [
        {
            "code": code,
            "name": CURRENCY_NAMES.get(code, code)
        }
        for code in sorted(RATES)
    ]

    return jsonify(result), 200


@app.route("/convert", methods=["GET"])
def convert():
    """Convert an amount between two supported currencies."""

    amount_str = request.args.get("amount")

    # Accept all naming styles used by the team / UI
    from_cur = (
        request.args.get("from_currency")
        or request.args.get("from")
        or request.args.get("fromCurrency")
    )

    to_cur = (
        request.args.get("to_currency")
        or request.args.get("to")
        or request.args.get("toCurrency")
    )

    # Validate required parameters
    if not amount_str or not from_cur or not to_cur:
        return jsonify({
            "error": (
                "Missing required parameters: "
                "amount, from_currency, to_currency"
            ),
            "supported": sorted(RATES.keys())
        }), 400

    # Validate amount
    try:
        amount = float(amount_str)

        if not math.isfinite(amount):
            raise ValueError

    except ValueError:
        return jsonify({
            "error": "amount must be a finite number"
        }), 400

    # Normalize currency codes
    from_cur = from_cur.strip().upper()
    to_cur = to_cur.strip().upper()

    # Calculate exchange rate
    rate = get_rate(from_cur, to_cur)

    if rate is None:
        return jsonify({
            "error": "Unsupported currency code",
            "supported": sorted(RATES.keys())
        }), 400

    # Convert the amount
    converted = amount * rate

    if not math.isfinite(converted):
        return jsonify({
            "error": "Converted amount is too large"
        }), 400

    converted = round(converted, 2)

    # Display conversion in the service terminal
    print("\nCurrency Conversion Request")
    print("-" * 40)
    print(f"Amount:          {amount}")
    print(f"From Currency:   {from_cur}")
    print(f"To Currency:     {to_cur}")
    print(f"Exchange Rate:   {round(rate, 6)}")
    print(f"Converted Amount: {converted} {to_cur}")
    print("-" * 40)

    # Return JSON response
    return jsonify({
        "amount": amount,
        "fromCurrency": from_cur,
        "toCurrency": to_cur,
        "exchangeRate": round(rate, 6),
        "convertedAmount": converted
    }), 200


if __name__ == "__main__":

    print("=" * 58)
    print("  TripEase - Currency Converter Microservice")
    print("  Small Pool Microservice")
    print("  Running on http://127.0.0.1:8003")
    print("=" * 58)

    # Display all supported currencies
    display_supported_currencies()

    # Display available API endpoints
    print("\nAvailable API Endpoints:")
    print("-" * 58)
    print("GET /health     - Check service status")
    print("GET /currencies - List supported currencies")
    print("GET /convert    - Convert currency")

    print("\nExample Request:")
    print(
        "http://127.0.0.1:8003/convert"
        "?amount=100&from_currency=USD&to_currency=EUR"
    )

    print("=" * 58)

    app.run(host="127.0.0.1", port=8003, debug=False)
