"""
Car Search API - mock of the AutoLease leasing catalogue for the Contoso Company Car Assistant.

Azure Functions, Python v2 programming model.

Endpoints (both need the function key, header: x-functions-key):
  GET /api/cars?fuelType=&maxPrice=&seats=&minRangeKm=&top=3
  GET /api/cars/{id}

Business rules (45 000 EUR cap, electric/hybrid only) live in the agent's
company-car-request skill, not here. This API only filters the catalogue and
never returns more than 3 cars.
"""

import json

import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

MAX_RESULTS = 3
FUEL_TYPES = {"electric": "Electric", "hybrid": "Hybrid"}

# Mock catalogue. Same shape as the expected AutoLease API.
# Prices are fictional, in EUR including VAT. rangeKm is the total driving range
# (full charge for electric cars, full tank plus battery for hybrids).
CARS = [
    {"id": "AL-1001", "make": "Toyota", "model": "Corolla Touring Sports Hybrid", "bodyType": "Estate", "fuelType": "Hybrid", "priceEur": 31900, "seats": 5, "rangeKm": 900, "bootLitres": 598, "deliveryWeeks": 8},
    {"id": "AL-1002", "make": "Skoda", "model": "Superb Combi iV", "bodyType": "Estate", "fuelType": "Hybrid", "priceEur": 41900, "seats": 5, "rangeKm": 850, "bootLitres": 510, "deliveryWeeks": 12},
    {"id": "AL-1003", "make": "Ford", "model": "Kuga Plug-in Hybrid", "bodyType": "SUV", "fuelType": "Hybrid", "priceEur": 41500, "seats": 5, "rangeKm": 800, "bootLitres": 412, "deliveryWeeks": 10},
    {"id": "AL-1004", "make": "Hyundai", "model": "Tucson Hybrid", "bodyType": "SUV", "fuelType": "Hybrid", "priceEur": 39500, "seats": 5, "rangeKm": 850, "bootLitres": 616, "deliveryWeeks": 6},
    {"id": "AL-1005", "make": "Kia", "model": "Niro Hybrid", "bodyType": "SUV", "fuelType": "Hybrid", "priceEur": 30500, "seats": 5, "rangeKm": 900, "bootLitres": 451, "deliveryWeeks": 5},
    {"id": "AL-1006", "make": "Renault", "model": "Clio E-Tech Full Hybrid", "bodyType": "Hatchback", "fuelType": "Hybrid", "priceEur": 22900, "seats": 5, "rangeKm": 900, "bootLitres": 301, "deliveryWeeks": 4},
    {"id": "AL-1007", "make": "Toyota", "model": "RAV4 Plug-in Hybrid", "bodyType": "SUV", "fuelType": "Hybrid", "priceEur": 46900, "seats": 5, "rangeKm": 950, "bootLitres": 520, "deliveryWeeks": 14},
    {"id": "AL-1008", "make": "Volvo", "model": "XC60 T6 Plug-in Hybrid", "bodyType": "SUV", "fuelType": "Hybrid", "priceEur": 58900, "seats": 5, "rangeKm": 800, "bootLitres": 468, "deliveryWeeks": 16},
    {"id": "AL-2001", "make": "Dacia", "model": "Spring Electric", "bodyType": "Hatchback", "fuelType": "Electric", "priceEur": 18900, "seats": 4, "rangeKm": 220, "bootLitres": 308, "deliveryWeeks": 4},
    {"id": "AL-2002", "make": "MG", "model": "MG4 Electric", "bodyType": "Hatchback", "fuelType": "Electric", "priceEur": 29900, "seats": 5, "rangeKm": 435, "bootLitres": 363, "deliveryWeeks": 6},
    {"id": "AL-2003", "make": "Skoda", "model": "Enyaq 85", "bodyType": "SUV", "fuelType": "Electric", "priceEur": 43900, "seats": 5, "rangeKm": 570, "bootLitres": 585, "deliveryWeeks": 10},
    {"id": "AL-2004", "make": "Volkswagen", "model": "ID.4 Pro", "bodyType": "SUV", "fuelType": "Electric", "priceEur": 44500, "seats": 5, "rangeKm": 550, "bootLitres": 543, "deliveryWeeks": 12},
    {"id": "AL-2005", "make": "Hyundai", "model": "Ioniq 6 Long Range", "bodyType": "Sedan", "fuelType": "Electric", "priceEur": 44900, "seats": 5, "rangeKm": 614, "bootLitres": 401, "deliveryWeeks": 9},
    {"id": "AL-2006", "make": "BMW", "model": "i4 eDrive40", "bodyType": "Sedan", "fuelType": "Electric", "priceEur": 57500, "seats": 5, "rangeKm": 590, "bootLitres": 470, "deliveryWeeks": 18},
    {"id": "AL-2007", "make": "Kia", "model": "EV9 Long Range", "bodyType": "SUV", "fuelType": "Electric", "priceEur": 59900, "seats": 7, "rangeKm": 505, "bootLitres": 828, "deliveryWeeks": 20},
]


def _json(body, status=200):
    return func.HttpResponse(
        json.dumps(body, ensure_ascii=False),
        status_code=status,
        mimetype="application/json",
    )


def _error(message, status=400):
    return _json({"error": message}, status)


def _number(req, name):
    """Read an optional numeric query parameter. Returns (value, error)."""
    raw = req.params.get(name)
    if raw is None or raw.strip() == "":
        return None, None
    try:
        value = float(raw)
    except ValueError:
        return None, f"{name} must be a number, got '{raw}'."
    if value < 0:
        return None, f"{name} can't be negative."
    return value, None


@app.route(route="cars", methods=["GET"])
def search_cars(req: func.HttpRequest) -> func.HttpResponse:
    """Filter the catalogue. Most expensive first within the limits, at most 3 cars."""
    fuel_raw = (req.params.get("fuelType") or "").strip()
    fuel = None
    if fuel_raw:
        fuel = FUEL_TYPES.get(fuel_raw.lower())
        if fuel is None:
            return _error(f"fuelType must be Electric or Hybrid, got '{fuel_raw}'.")

    filters = {}
    for name in ("maxPrice", "seats", "minRangeKm", "top"):
        value, err = _number(req, name)
        if err:
            return _error(err)
        filters[name] = value

    top = MAX_RESULTS if filters["top"] is None else int(filters["top"])
    top = max(1, min(top, MAX_RESULTS))

    result = [
        car for car in CARS
        if (fuel is None or car["fuelType"] == fuel)
        and (filters["maxPrice"] is None or car["priceEur"] <= filters["maxPrice"])
        and (filters["seats"] is None or car["seats"] >= filters["seats"])
        and (filters["minRangeKm"] is None or car["rangeKm"] >= filters["minRangeKm"])
    ]
    result.sort(key=lambda car: car["priceEur"], reverse=True)
    return _json(result[:top])


@app.route(route="cars/{id}", methods=["GET"])
def get_car(req: func.HttpRequest) -> func.HttpResponse:
    """Return one car by id."""
    car_id = (req.route_params.get("id") or "").strip().upper()
    car = next((c for c in CARS if c["id"] == car_id), None)
    if car is None:
        return _error(f"No car with id '{car_id}'.", 404)
    return _json(car)
