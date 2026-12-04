
# Currency Converter Microservice

## Overview

The Currency Converter Microservice converts monetary amounts
between supported currencies using predefined exchange rates.

This microservice is integrated with the TripEase Personal
Travel Planner as the Small Pool microservice.

## Features

- Convert amounts between supported currencies.
- Retrieve all supported currencies.
- Display exchange rates and converted amounts.
- Validate currency codes and numeric amounts.
- Check microservice availability.
- Display supported currencies in the terminal at startup.

## Technologies

- Python 3
- Flask
- HTTP REST API
- JSON

## Installation

```bash
pip install flask requests
```

## Running the Microservice

```bash
python3 currency_service.py
```

Base URL:

http://127.0.0.1:8003

## Supported Currencies

| Code | Currency | Rate per USD |
|---|---|---:|
| USD | US Dollar | 1.0 |
| EUR | Euro | 0.92 |
| GBP | British Pound | 0.79 |
| JPY | Japanese Yen | 149.2 |
| CAD | Canadian Dollar | 1.36 |
| AUD | Australian Dollar | 1.52 |
| CHF | Swiss Franc | 0.88 |
| CNY | Chinese Yuan | 7.24 |
| INR | Indian Rupee | 83.5 |
| MXN | Mexican Peso | 17.1 |

## Communication Contract

The microservice communicates with client programs through
HTTP requests and JSON responses.

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check service status |
| GET | /currencies | List supported currencies |
| GET | /convert | Convert currency |

### REQUEST Data

Send an HTTP GET request to `/convert` with the following
query parameters:

| Parameter | Type | Required |
|---|---|---|
| amount | Number | Yes |
| from_currency | String | Yes |
| to_currency | String | Yes |

Example Python request:

```python
import requests

response = requests.get(
    "http://127.0.0.1:8003/convert",
    params={
        "amount": 100,
        "from_currency": "USD",
        "to_currency": "JPY"
    },
    timeout=4
)

response.raise_for_status()
print(response.json())
```

### RECEIVE Data

The microservice returns an HTTP response containing JSON.

Example response:

```json
{
    "amount": 100.0,
    "fromCurrency": "USD",
    "toCurrency": "JPY",
    "exchangeRate": 149.2,
    "convertedAmount": 14920.0
}
```

### Retrieve Supported Currencies

```python
response = requests.get(
    "http://127.0.0.1:8003/currencies",
    timeout=4
)

response.raise_for_status()
print(response.json())
```

Example response excerpt:

```json
[
    {
        "code": "AUD",
        "name": "Australian Dollar"
    },
    {
        "code": "CAD",
        "name": "Canadian Dollar"
    }
]
```

The complete response contains all ten supported currencies.

## Conversion Formula

exchangeRate = RATES[to_currency] / RATES[from_currency]

convertedAmount = amount * exchangeRate

The converted amount is rounded to two decimal places.

## UML Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant M as Main Program
    participant C as Currency Service

    U->>M: Open Currency Converter
    M->>C: GET /currencies
    C-->>M: Supported currencies (JSON)
    M-->>U: Display currency options

    U->>M: Enter amount and currencies
    M->>C: GET /convert
    C->>C: Calculate converted amount
    C-->>M: Conversion result (JSON)
    M-->>U: Display converted amount
```

## Error Handling

- 200: Successful request.
- 400: Missing parameters, invalid amount,
  or unsupported currency.

## Health Check

```bash
curl http://127.0.0.1:8003/health
```

Expected response:

```json
{
    "status": "ok"
}
```

## Testing

```bash
curl http://127.0.0.1:8003/currencies
```

```bash
curl "http://127.0.0.1:8003/convert?amount=100&from_currency=USD&to_currency=JPY"
```

## Limitations

- Exchange rates are fixed.
- Live exchange-rate data is not supported.
- The service runs locally on port 8003.

## Integration

The TripEase Main Program communicates with this
microservice programmatically using the requests library.

The microservice runs in a separate process and does not
require direct function calls from the Main Program.
