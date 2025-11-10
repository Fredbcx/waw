# WAW API Reference

Quick reference for testing WAW services.

## Base URLs

**Production (Live):**
```
https://web-production-73c2.up.railway.app
```

**Local Development:**
```
http://localhost:5000
```

**Note:** Examples below use production URL. Replace with `localhost:5000` for local testing.

---

## Discovery

### Get Manifest

**Request:**
```bash
curl https://web-production-73c2.up.railway.app/agent-manifest.json | jq
```

**Response:**
```json
{
  "version": "1.0",
  "metadata": {
    "name": "WAW PoC Service",
    "description": "Proof of concept implementation"
  },
  "agents": [...]
}
```

---

## Echo Service

### Echo Message

**Endpoint:** `POST /api/agent/echo-service/echo`

**Request:**
```bash
curl -X POST https://web-production-73c2.up.railway.app/api/agent/echo-service/echo \
  -H "Content-Type: application/json" \
  -d '{"params": {"message": "Hello WAW!"}}' | jq
```

**Response:**
```json
{
  "result": {
    "echo": "Hello WAW!",
    "timestamp": "2025-11-08T14:30:00Z",
    "length": 10
  }
}
```

---

## Calculator Service

### Calculate Expression

**Endpoint:** `POST /api/agent/calculator-service/calculate`

**Request:**
```bash
curl -X POST https://web-production-73c2.up.railway.app/api/agent/calculator-service/calculate \
  -H "Content-Type: application/json" \
  -d '{"params": {"expression": "(10 + 5) * 2"}}' | jq
```

**Response:**
```json
{
  "result": {
    "expression": "(10 + 5) * 2",
    "result": 30
  }
}
```

### Calculate Statistics

**Endpoint:** `POST /api/agent/calculator-service/statistics`

**Request:**
```bash
curl -X POST https://web-production-73c2.up.railway.app/api/agent/calculator-service/statistics \
  -H "Content-Type: application/json" \
  -d '{"params": {"numbers": [1, 2, 3, 4, 5, 10, 15, 20]}}' | jq
```

---

## Weather Service

### Current Weather

**Endpoint:** `POST /api/agent/weather-service/current-weather`

**Request:**
```bash
curl -X POST https://web-production-73c2.up.railway.app/api/agent/weather-service/current-weather \
  -H "Content-Type: application/json" \
  -d '{"params": {"city": "Milan", "units": "metric"}}' | jq
```

**Response:**
```json
{
  "result": {
    "city": "Milan",
    "country": "IT",
    "temperature": 18.5,
    "feels_like": 17.2,
    "humidity": 65,
    "description": "partly cloudy",
    "wind_speed": 3.5
  }
}
```

### Forecast

**Endpoint:** `POST /api/agent/weather-service/forecast`

**Request:**
```bash
curl -X POST https://web-production-73c2.up.railway.app/api/agent/weather-service/forecast \
  -H "Content-Type: application/json" \
  -d '{"params": {"city": "London", "days": 3, "units": "metric"}}' | jq
```

**Supported Cities:**
Milan, Rome, Berlin, Madrid, Barcelona, Amsterdam, Vienna, Lisbon, Munich, Dublin, Zurich, London, New York, Tokyo, Paris, Sydney

---

## Booking Service

### Search Restaurants

**Endpoint:** `POST /api/agent/booking-service/search-restaurants`

**Request:**
```bash
curl -X POST https://web-production-73c2.up.railway.app/api/agent/booking-service/search-restaurants \
  -H "Content-Type: application/json" \
  -d '{"params": {"cuisine": "Italian", "location": "Downtown"}}' | jq
```

**Optional Parameters:**
- `cuisine`: Filter by cuisine type
- `location`: Filter by location
- `min_capacity`: Minimum table capacity
- `max_capacity`: Maximum table capacity

### Check Availability

**Endpoint:** `POST /api/agent/booking-service/check-availability`

**Request:**
```bash
curl -X POST https://web-production-73c2.up.railway.app/api/agent/booking-service/check-availability \
  -H "Content-Type: application/json" \
  -d '{
    "params": {
      "restaurant_name": "la-bella-vita",
      "date": "2025-11-10",
      "time": "19:00",
      "party_size": 4
    }
  }' | jq
```

### Create Booking

**Endpoint:** `POST /api/agent/booking-service/create-booking`

**Request:**
```bash
curl -X POST https://web-production-73c2.up.railway.app/api/agent/booking-service/create-booking \
  -H "Content-Type: application/json" \
  -d '{
    "params": {
      "restaurant_name": "la-bella-vita",
      "date": "2025-11-10",
      "time": "19:00",
      "party_size": 4,
      "customer_name": "Alice Smith",
      "customer_phone": "+39 333 1234567"
    }
  }' | jq
```

**Response:**
```json
{
  "result": {
    "booking_id": "A1B2C3D4",
    "restaurant": "La Bella Vita",
    "date": "2025-11-10",
    "time": "19:00",
    "party_size": 4,
    "customer_name": "Alice Smith",
    "table_number": 5,
    "status": "confirmed"
  }
}
```

### Cancel Booking

**Endpoint:** `POST /api/agent/booking-service/cancel-booking`

**Request:**
```bash
curl -X POST https://web-production-73c2.up.railway.app/api/agent/booking-service/cancel-booking \
  -H "Content-Type: application/json" \
  -d '{
    "params": {
      "restaurant_name": "la-bella-vita",
      "booking_id": "A1B2C3D4"
    }
  }' | jq
```

---

## Available Restaurants

| Restaurant | ID | Cuisine | Location | Capacity |
|------------|----|---------| ---------|----------|
| La Bella Vita | `la-bella-vita` | Italian | Downtown | 50 |
| Osteria Romana | `osteria-romana` | Italian | Downtown | 55 |
| Pizzeria Napoli | `pizzeria-napoli` | Italian | Midtown | 40 |
| El Tapas Bar | `el-tapas-bar` | Spanish | Downtown | 30 |
| Casa Barcelona | `casa-barcelona` | Spanish | Midtown | 45 |
| Sakura Sushi | `sakura-sushi` | Japanese | Midtown | 30 |
| Sushi Master | `sushi-master` | Japanese | Downtown | 35 |
| Tokyo Ramen | `tokyo-ramen` | Japanese | Eastside | 25 |
| Le Bistro | `le-bistro` | French | Westside | 40 |
| Le Gourmet | `le-gourmet` | French | Downtown | 50 |
| Taj Palace | `taj-palace` | Indian | Eastside | 60 |
| Spice Garden | `spice-garden` | Indian | Midtown | 55 |
| Dragon Wok | `dragon-wok` | Chinese | Downtown | 60 |
| Thai Lotus | `thai-lotus` | Thai | Midtown | 38 |
| The Steakhouse | `the-steakhouse` | American | Downtown | 45 |

*(25 total restaurants available)*

---

## Error Responses

All services return errors in standardized format:
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error description"
  }
}
```

**Common Error Codes:**
- `INVALID_REQUEST` - Malformed request
- `MISSING_PARAMETER` - Required parameter missing
- `VALIDATION_ERROR` - Parameter validation failed
- `NOT_FOUND` - Resource not found
- `INTERNAL_ERROR` - Server error

---

## Local Development

To run services locally:
```bash
# Start server
cd src/server
python server.py

# Server available at http://localhost:5000
# Replace production URL with localhost in examples above
```

---

## PowerShell Testing (Windows)

Automated test scripts:
```powershell

# Test locally
.\scripts\test_all_services.ps1
```

---

## Live Dashboard

Monitor real-time usage:
**https://web-production-73c2.up.railway.app/demo**
```

---
