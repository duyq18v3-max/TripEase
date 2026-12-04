
# TripEase - Personal Travel Planner

## Overview

TripEase is a personal travel planning application that helps
users organize their trips, destinations, itineraries, expenses,
accommodations, and currency conversions in one application.

The application provides a graphical user interface built with
Python and Tkinter. It integrates four independent microservices
through HTTP requests and JSON responses.

## Product Goal

The goal of TripEase is to help travelers plan and manage their
trips with less stress by providing a centralized application
for organizing travel-related information.

## Features

### Trip Management

- Create new trips.
- View existing trips.
- Edit trip information.
- Delete trips.
- Add destinations.
- Save trip information locally.
- Access help and application instructions.

### Currency Conversion

- View supported currencies.
- Select source and target currencies.
- Convert monetary amounts.
- Display exchange rates.
- Display converted amounts.

### Itinerary Management

- Add travel activities.
- View scheduled activities.
- Edit existing activities.
- Delete activities.
- Organize activities by date and time.
- Store activity locations and notes.

### Expense Tracking

- Record travel expenses.
- View individual expenses.
- Delete expenses.
- Calculate total trip spending.
- View spending by category.

### Accommodation Management

- Add accommodation information.
- View saved accommodations.
- Delete accommodations.
- Store accommodation names and addresses.
- Record check-in and check-out dates.
- Store additional notes.

### Microservice Status

- Check the availability of all four microservices.
- Display error messages when a service is unavailable.

## Repository Structure

```text
TripEase/
├── README.md
├── requirements.txt
├── trip_gui.py
├── currency_service.py
├── itinerary_service.py
├── expense_service.py
├── accommodation_service.py
└── trips.json
```

## Technologies Used

- Python 3
- Tkinter
- Flask
- Requests
- REST API
- HTTP
- JSON
- Git and GitHub

## Microservices

TripEase integrates one Small Pool microservice and three
Big Pool microservices.

| Microservice | Pool | Port |
|---|---|---|
| Currency Converter | Small Pool | 8003 |
| Itinerary Management | Big Pool | 8005 |
| Expense Tracking | Big Pool | 8006 |
| Accommodation Management | Big Pool | 8007 |

Each microservice runs independently in its own process.

The Main Program communicates with each microservice through
HTTP requests and JSON responses without importing or directly
calling functions from the microservice implementations.

## System Architecture

```mermaid
flowchart TD
    U[User] --> GUI[TripEase Main Program]
    GUI <--> C[Currency Converter - Port 8003]
    GUI <--> I[Itinerary Service - Port 8005]
    GUI <--> E[Expense Service - Port 8006]
    GUI <--> A[Accommodation Service - Port 8007]
    GUI <--> J[(trips.json)]
```

## Installation

### Requirements

- Python 3
- pip
- Tkinter
- Flask
- Requests

### Install Dependencies

Run the following command from the project directory:

```bash
python3 -m pip install -r requirements.txt
```

Alternatively:

```bash
python3 -m pip install flask requests
```

To verify that Tkinter is installed:

```bash
python3 -m tkinter
```

## Running the Application

Start each microservice in a separate terminal.

### Terminal 1 - Currency Converter

```bash
python3 currency_service.py
```

Base URL:

http://127.0.0.1:8003

### Terminal 2 - Itinerary Service

```bash
python3 itinerary_service.py
```

Base URL:

http://127.0.0.1:8005

### Terminal 3 - Expense Service

```bash
python3 expense_service.py
```

Base URL:

http://127.0.0.1:8006

### Terminal 4 - Accommodation Service

```bash
python3 accommodation_service.py
```

Base URL:

http://127.0.0.1:8007

### Terminal 5 - Main Program

```bash
python3 trip_gui.py
```

All four microservices should be running before using their
corresponding features in the Main Program.

---

# Microservice Communication Contracts

## 1. Currency Converter Microservice

### Overview

The Currency Converter Microservice converts monetary amounts
between supported currencies using predefined exchange rates.

- Pool: Small Pool
- Port: 8003
- Protocol: HTTP
- Data format: JSON

### Supported Currencies

| Code | Currency | Fixed Rate per USD |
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

Exchange rates are predefined and are not retrieved from a
live exchange-rate provider.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check service status |
| GET | /currencies | List supported currencies |
| GET | /convert | Convert a monetary amount |

### Retrieve Supported Currencies

Request:

```http
GET /currencies
```

Python example:

```python
import requests

response = requests.get(
    "http://127.0.0.1:8003/currencies"
)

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

### Convert Currency

Request parameters:

| Parameter | Type | Required |
|---|---|---|
| amount | Number | Yes |
| from_currency | String | Yes |
| to_currency | String | Yes |

Python example:

```python
import requests

response = requests.get(
    "http://127.0.0.1:8003/convert",
    params={
        "amount": 100,
        "from_currency": "USD",
        "to_currency": "JPY"
    }
)

print(response.json())
```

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

### UML Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant M as Main Program
    participant C as Currency Service

    U->>M: Open Currency Converter
    M->>C: GET /currencies
    C-->>M: Supported currencies (JSON)
    M-->>U: Display currency selections

    U->>M: Enter amount and currencies
    M->>C: GET /convert
    C-->>M: Converted amount and exchange rate
    M-->>U: Display conversion result
```

---

## 2. Itinerary Management Microservice

### Overview

The Itinerary Microservice allows users to organize and manage
travel activities associated with a specific trip.

- Pool: Big Pool
- Port: 8005
- Protocol: HTTP
- Data format: JSON

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check service status |
| POST | /itinerary | Add an activity |
| GET | /itinerary/{trip_id} | Retrieve activities |
| PATCH | /itinerary/{trip_id}/{activity_id} | Update an activity |
| DELETE | /itinerary/{trip_id}/{activity_id} | Delete an activity |

### Add an Activity

Request body:

| Field | Type | Required |
|---|---|---|
| tripId | String | Yes |
| date | String | Yes |
| title | String | Yes |
| time | String | No |
| location | String | No |
| notes | String | No |

Python example:

```python
import requests

response = requests.post(
    "http://127.0.0.1:8005/itinerary",
    json={
        "tripId": "japan-vacation",
        "date": "2026-12-21",
        "title": "Visit Sensoji Temple",
        "time": "09:00",
        "location": "Tokyo, Japan",
        "notes": "Bring a camera"
    }
)

print(response.json())
```

Example response excerpt:

```json
{
    "activityId": "generated-activity-id",
    "tripId": "japan-vacation",
    "date": "2026-12-21",
    "title": "Visit Sensoji Temple",
    "time": "09:00",
    "location": "Tokyo, Japan",
    "notes": "Bring a camera"
}
```

### Retrieve Activities

```python
response = requests.get(
    "http://127.0.0.1:8005/itinerary/japan-vacation"
)

print(response.json())
```

Example response excerpt:

```json
{
    "tripId": "japan-vacation",
    "count": 1,
    "activities": [
        {
            "activityId": "generated-activity-id",
            "date": "2026-12-21",
            "title": "Visit Sensoji Temple",
            "time": "09:00",
            "location": "Tokyo, Japan"
        }
    ]
}
```

### Update an Activity

```python
response = requests.patch(
    "http://127.0.0.1:8005/itinerary/"
    "japan-vacation/generated-activity-id",
    json={
        "time": "10:00"
    }
)

print(response.json())
```

### Delete an Activity

```python
response = requests.delete(
    "http://127.0.0.1:8005/itinerary/"
    "japan-vacation/generated-activity-id"
)

print(response.json())
```

### UML Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant M as Main Program
    participant I as Itinerary Service

    U->>M: Enter activity information
    M->>I: POST /itinerary (JSON)
    I-->>M: Created activity (JSON)
    M-->>U: Display confirmation

    U->>M: View itinerary
    M->>I: GET /itinerary/{trip_id}
    I-->>M: List of activities (JSON)
    M-->>U: Display itinerary
```

---

## 3. Expense Tracking Microservice

### Overview

The Expense Tracking Microservice helps users record and
monitor travel expenses and calculate total spending.

- Pool: Big Pool
- Port: 8006
- Protocol: HTTP
- Data format: JSON

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check service status |
| POST | /expenses | Record an expense |
| GET | /expenses/{trip_id} | Retrieve expenses |
| GET | /expenses/{trip_id}/total | Calculate total spending |
| DELETE | /expenses/{trip_id}/{expense_id} | Delete an expense |

### Record an Expense

Request body:

| Field | Type | Required |
|---|---|---|
| tripId | String | Yes |
| amount | Number | Yes |
| description | String | Yes |
| category | String | No |
| date | String | No |

Python example:

```python
import requests

response = requests.post(
    "http://127.0.0.1:8006/expenses",
    json={
        "tripId": "japan-vacation",
        "amount": 50.00,
        "description": "Lunch",
        "category": "food",
        "date": "2026-12-21"
    }
)

print(response.json())
```

Example response excerpt:

```json
{
    "expenseId": "generated-expense-id",
    "tripId": "japan-vacation",
    "amount": 50.0,
    "description": "Lunch",
    "category": "food",
    "date": "2026-12-21"
}
```

### Retrieve Expenses

```python
response = requests.get(
    "http://127.0.0.1:8006/expenses/japan-vacation"
)

print(response.json())
```

### Retrieve Total Spending

```python
response = requests.get(
    "http://127.0.0.1:8006/expenses/japan-vacation/total"
)

print(response.json())
```

Example response excerpt:

```json
{
    "tripId": "japan-vacation",
    "total": 50.0,
    "count": 1,
    "byCategory": {
        "food": 50.0
    }
}
```

### Filter Spending by Category

```python
response = requests.get(
    "http://127.0.0.1:8006/expenses/japan-vacation/total",
    params={
        "category": "food"
    }
)

print(response.json())
```

The category parameter filters the total spending calculation.
The byCategory field provides the category breakdown.

### Delete an Expense

```python
response = requests.delete(
    "http://127.0.0.1:8006/expenses/"
    "japan-vacation/generated-expense-id"
)

print(response.json())
```

### UML Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant M as Main Program
    participant E as Expense Service

    U->>M: Enter expense information
    M->>E: POST /expenses (JSON)
    E-->>M: Created expense (JSON)
    M-->>U: Display confirmation

    U->>M: View total spending
    M->>E: GET /expenses/{trip_id}/total
    E-->>M: Total and category breakdown
    M-->>U: Display expense summary
```

---

## 4. Accommodation Management Microservice

### Overview

The Accommodation Microservice allows users to save and
manage lodging information associated with their trips.

- Pool: Big Pool
- Port: 8007
- Protocol: HTTP
- Data format: JSON

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check service status |
| POST | /accommodations | Add an accommodation |
| GET | /accommodations/{trip_id} | Retrieve accommodations |
| DELETE | /accommodations/{trip_id}/{acc_id} | Delete an accommodation |

### Add an Accommodation

Request body:

| Field | Type | Required |
|---|---|---|
| tripId | String | Yes |
| name | String | Yes |
| address | String | No |
| checkIn | String | No |
| checkOut | String | No |
| notes | String | No |

Python example:

```python
import requests

response = requests.post(
    "http://127.0.0.1:8007/accommodations",
    json={
        "tripId": "japan-vacation",
        "name": "Tokyo Hotel",
        "address": "Tokyo, Japan",
        "checkIn": "2026-12-20",
        "checkOut": "2026-12-25",
        "notes": "Reservation confirmed"
    }
)

print(response.json())
```

Example response excerpt:

```json
{
    "accommodationId": "generated-accommodation-id",
    "tripId": "japan-vacation",
    "name": "Tokyo Hotel",
    "address": "Tokyo, Japan",
    "checkIn": "2026-12-20",
    "checkOut": "2026-12-25",
    "notes": "Reservation confirmed"
}
```

### Retrieve Accommodations

```python
response = requests.get(
    "http://127.0.0.1:8007/accommodations/japan-vacation"
)

print(response.json())
```

Example response excerpt:

```json
{
    "tripId": "japan-vacation",
    "count": 1,
    "accommodations": [
        {
            "accommodationId": "generated-accommodation-id",
            "name": "Tokyo Hotel",
            "address": "Tokyo, Japan",
            "checkIn": "2026-12-20",
            "checkOut": "2026-12-25"
        }
    ]
}
```

### Delete an Accommodation

```python
response = requests.delete(
    "http://127.0.0.1:8007/accommodations/"
    "japan-vacation/generated-accommodation-id"
)

print(response.json())
```

### UML Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant M as Main Program
    participant A as Accommodation Service

    U->>M: Enter accommodation information
    M->>A: POST /accommodations (JSON)
    A-->>M: Created accommodation (JSON)
    M-->>U: Display confirmation

    U->>M: View accommodations
    M->>A: GET /accommodations/{trip_id}
    A-->>M: List of accommodations (JSON)
    M-->>U: Display accommodations
```

---

## Programmatic Communication

The Main Program uses the Python requests library to
communicate with all four microservices.

The following HTTP methods are supported:

- GET: Retrieve information.
- POST: Create new records.
- PATCH: Update existing records.
- DELETE: Remove existing records.

The Main Program uses a shared HTTP request function to
send requests to the appropriate microservice.

```python
response = requests.request(
    method,
    url,
    params=params,
    json=data,
    timeout=4
)
```

The response is converted from JSON into Python data:

```python
result = response.json()
```

The Main Program does not import any microservice
implementation or directly call its functions.

All communication occurs programmatically through HTTP
requests and responses.

## Independent Processes

The application consists of five independent processes.

| Process | Program | Port |
|---|---|---|
| 1 | trip_gui.py | N/A |
| 2 | currency_service.py | 8003 |
| 3 | itinerary_service.py | 8005 |
| 4 | expense_service.py | 8006 |
| 5 | accommodation_service.py | 8007 |

Each process can be started independently.

The microservices do not require direct user interaction.
Users interact with the Main Program, which communicates
with the microservices automatically.

## Health Checks

All four microservices provide a health endpoint.

```http
GET /health
```

Expected response:

```json
{
    "status": "ok"
}
```

Test the services using the following commands:

```bash
curl http://127.0.0.1:8003/health
curl http://127.0.0.1:8005/health
curl http://127.0.0.1:8006/health
curl http://127.0.0.1:8007/health
```

The Main Program also provides a Service Status feature
that checks all four microservices automatically.

## HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 | Successful request |
| 201 | Resource successfully created |
| 400 | Invalid request or missing information |
| 404 | Requested resource not found |
| 500 | Internal server error |

## Data Storage

### Main Program

Trip information is stored locally in trips.json.

Each trip has an identifier that associates the trip with
records stored by the microservices.

### Currency Converter

Currency exchange rates are stored in a predefined Python
dictionary.

### Big Pool Microservices

The Itinerary, Expense, and Accommodation microservices
store their records in memory.

Records stored by these microservices are lost when the
corresponding service is restarted.

Deleting a local trip does not automatically delete its
associated records from the microservices.

## Error Handling

The application includes error handling for:

- Missing required information.
- Invalid numeric input.
- Invalid date and time formats.
- Unsupported currency codes.
- Invalid expense amounts.
- Invalid accommodation date ranges.
- Unavailable microservices.
- HTTP request failures.
- Request timeouts.
- Invalid JSON responses.

## User Interface and Inclusivity

TripEase uses a graphical user interface designed to
provide clear navigation and understandable interactions.

The interface includes:

- Clearly labeled buttons.
- Input validation.
- Error messages.
- Confirmation messages.
- Help and application instructions.
- Consistent navigation.
- Supported currency dropdown menus.
- Confirmation before deleting records.

## Testing

### Main Program

- Create a new trip.
- View the trip.
- Edit trip information.
- Add a destination.
- Delete a trip.
- Restart the Main Program and verify saved trips.

### Currency Converter

- Retrieve supported currencies.
- Convert USD to JPY.
- Verify the converted amount.
- Test an unsupported currency.
- Test invalid numeric input.

### Itinerary Service

- Add an activity.
- Retrieve activities.
- Edit an activity.
- Delete an activity.

### Expense Service

- Record an expense.
- Retrieve expenses.
- Calculate total spending.
- View spending by category.
- Delete an expense.

### Accommodation Service

- Add an accommodation.
- Retrieve accommodations.
- Delete an accommodation.
- Test invalid check-in and check-out dates in the GUI.

### Integration Testing

- Start all four microservices.
- Start the Main Program.
- Check all microservice statuses.
- Test each integrated feature through the GUI.
- Verify HTTP requests and JSON responses.
- Stop a microservice and verify error handling.

## Milestone #3 - Big Pool Implementation and Integration

The following features were added or integrated during
Milestone #3:

- Small Pool Currency Converter integration.
- Big Pool Itinerary Management integration.
- Big Pool Expense Tracking integration.
- Big Pool Accommodation Management integration.
- Dynamic supported currency selection.
- Persistent trip identifiers.
- HTTP request and JSON response handling.
- Microservice health checks.
- Additional input validation.
- Microservice error handling.
- Updated graphical user interface.

The Main Program and all four microservices run in
separate processes and communicate without direct
function calls between programs.

## Known Limitations

- Currency exchange rates are fixed and are not updated
  automatically.
- Big Pool microservice records are stored in memory.
- Microservice records are lost when services restart.
- All expense amounts should use a consistent currency.
- Deleting a trip does not automatically delete remote records.
- HTTP requests may temporarily block the graphical interface
  while waiting for a response.
- Microservices currently run on localhost.

## Future Improvements

- Integrate a live currency exchange-rate API.
- Add persistent database storage for microservices.
- Add user authentication.
- Add travel budget limits.
- Add expense visualization charts.
- Add itinerary calendar views.
- Add accommodation editing.
- Add asynchronous HTTP communication.
- Deploy microservices to a cloud environment.
- Add automated integration tests.

## Portfolio Demonstration

The portfolio demonstration showcases:

1. The value TripEase provides to travelers.
2. Main Program features.
3. Small Pool Currency Converter integration.
4. Big Pool Itinerary integration.
5. Big Pool Expense integration.
6. Big Pool Accommodation integration.
7. Five independent running processes.
8. Programmatic HTTP requests and JSON responses.
9. Communication without direct function calls.

## Acknowledgments

Thank you to the instructional team and fellow students
who contributed to the development of the microservices
and provided feedback throughout the project.
