# WAW Examples

This document describes the realistic service examples included in this repository.

## Overview

The repository includes four example services demonstrating different aspects of the WAW protocol:

| Service | Type | Purpose |
|---------|------|---------|
| Echo | Query | Protocol basics |
| Calculator | Action | Mathematical operations |
| Weather | Query | External API integration |
| Booking | Action | Stateful operations |

## Echo Service (Demo)

**Purpose**: Demonstrate basic mechanics

**Capability**: `echo`
- Input: `{message: string}`
- Output: `{echo: string, timestamp: string, length: number}`

**Use Case**: Testing and validation

## Calculator Service (Demo)

**Purpose**: Demonstrate multiple capabilities per agent

**Capabilities**:
1. `calculate` - Evaluate mathematical expressions
2. `statistics` - Calculate statistics for number arrays

**Use Case**: Simple computational services

## Weather Service (Realistic)

**Purpose**: Demonstrate external API integration

**File**: `src/examples/weather_service.py`

### Features

- Integration with OpenWeatherMap API
- Mock data fallback (no API key required for testing)
- Support for metric and imperial units
- Current weather and multi-day forecasts

### Capabilities

#### 1. current-weather

Get current weather conditions for a city.

**Input**:
```json
{
  "city": "London",
  "units": "metric"  // optional: "metric" or "imperial"
}
```

**Output**:
```json
{
  "city": "London",
  "country": "GB",
  "temperature": 15.5,
  "feels_like": 13.2,
  "humidity": 72,
  "pressure": 1013,
  "description": "partly cloudy",
  "wind_speed": 4.5,
  "wind_direction": "NW",
  "timestamp": "2025-11-01T14:30:00Z",
  "units": "metric"
}
```

#### 2. forecast

Get weather forecast for upcoming days.

**Input**:
```json
{
  "city": "Tokyo",
  "days": 3,  // 1-5 days
  "units": "metric"
}
```

**Output**:
```json
{
  "city": "Tokyo",
  "country": "JP",
  "forecast": [
    {
      "date": "2025-11-02",
      "temperature_high": 18.7,
      "temperature_low": 15.5,
      "description": "light rain",
      "precipitation_chance": 30
    }
  ],
  "units": "metric"
}
```

### Implementation Notes

- Uses mock data by default
- Set `OPENWEATHERMAP_API_KEY` environment variable for real data
- Graceful fallback if API unavailable
- Demonstrates error handling for invalid cities

## Booking Service (Realistic)

**Purpose**: Demonstrate stateful operations and complex business logic

**File**: `src/examples/booking_service.py`

### Features

- In-memory state management
- 5 pre-configured restaurants
- Complex validation logic
- Multi-step workflows (search → check → book → cancel)

### Capabilities

#### 1. search-restaurants

Search for restaurants by criteria.

**Input**:
```json
{
  "cuisine": "Italian",     // optional
  "location": "Downtown",   // optional
  "min_capacity": 40        // optional
}
```

**Output**:
```json
{
  "restaurants": [
    {
      "name": "La Bella Vita",
      "cuisine": "Italian",
      "capacity": 50,
      "location": "Downtown"
    }
  ],
  "count": 1
}
```

#### 2. check-availability

Check if tables are available.

**Input**:
```json
{
  "restaurant_name": "la-bella-vita",
  "date": "2025-11-05",
  "time": "19:00",
  "party_size": 4
}
```

**Output**:
```json
{
  "available": true,
  "restaurant": "La Bella Vita",
  "date": "2025-11-05",
  "time": "19:00",
  "party_size": 4,
  "available_tables": 8
}
```

#### 3. create-booking

Create a new reservation.

**Input**:
```json
{
  "restaurant_name": "la-bella-vita",
  "date": "2025-11-05",
  "time": "19:00",
  "party_size": 4,
  "customer_name": "John Doe",
  "customer_phone": "+1-555-1234",
  "special_requests": "Window table if possible"
}
```

**Output**:
```json
{
  "booking_id": "ABC12345",
  "restaurant": "La Bella Vita",
  "date": "2025-11-05",
  "time": "19:00",
  "party_size": 4,
  "customer_name": "John Doe",
  "table_number": 5,
  "table_location": "window",
  "status": "confirmed",
  "created_at": "2025-11-01T14:30:00Z"
}
```

#### 4. cancel-booking

Cancel an existing booking.

**Input**:
```json
{
  "restaurant_name": "la-bella-vita",
  "booking_id": "ABC12345"
}
```

**Output**:
```json
{
  "booking_id": "ABC12345",
  "restaurant": "La Bella Vita",
  "status": "cancelled",
  "cancelled_at": "2025-11-01T15:00:00Z"
}
```

### Available Restaurants

| Name | ID | Cuisine | Location | Capacity |
|------|-----|---------|----------|----------|
| La Bella Vita | `la-bella-vita` | Italian | Downtown | 50 |
| Sakura Sushi | `sakura-sushi` | Japanese | Midtown | 30 |
| Le Bistro | `le-bistro` | French | Westside | 40 |
| Taj Palace | `taj-palace` | Indian | Eastside | 60 |
| The Steakhouse | `the-steakhouse` | American | Downtown | 45 |

### Implementation Notes

- In-memory storage (resets on restart)
- Validates dates (must be in future)
- Party size limits (1-20 people)
- Generates unique booking IDs
- Demonstrates complex business logic

## Running Examples

### Standalone Testing

```bash
# Test weather service
cd src/examples
python weather_service.py

# Test booking service
python booking_service.py
```

### Integrated Testing

```bash
# Terminal 1: Start server
cd src/server
python server.py

# Terminal 2: Run demo
cd src/examples
python enhanced_demo.py
```

## Complete Workflow Example

### Booking a Restaurant

```python
from src.client.client import WAWClient

client = WAWClient()
manifest = client.discover_manifest('http://localhost:5000')

booking_agent = client.find_agent_by_id(manifest, 'booking-service')

# Step 1: Search
response = client.invoke_capability(
    agent=booking_agent,
    capability_id='search-restaurants',
    params={'cuisine': 'Italian'}
)
restaurants = response['result']['restaurants']

# Step 2: Check availability
response = client.invoke_capability(
    agent=booking_agent,
    capability_id='check-availability',
    params={
        'restaurant_name': 'la-bella-vita',
        'date': '2025-11-05',
        'time': '19:00',
        'party_size': 4
    }
)

if response['result']['available']:
    # Step 3: Create booking
    response = client.invoke_capability(
        agent=booking_agent,
        capability_id='create-booking',
        params={
            'restaurant_name': 'la-bella-vita',
            'date': '2025-11-05',
            'time': '19:00',
            'party_size': 4,
            'customer_name': 'Alice Smith',
            'customer_phone': '+1-555-5678'
        }
    )
    
    booking_id = response['result']['booking_id']
    print(f"Booking confirmed: {booking_id}")
```

## Design Patterns Demonstrated

### 1. External API Integration (Weather)

- Fallback to mock data
- Error handling for API failures
- Rate limiting considerations
- Caching strategies

### 2. Stateful Operations (Booking)

- In-memory state management
- Transaction-like operations
- Validation and constraints
- CRUD pattern

### 3. Multi-Step Workflows

- Search → Filter → Select pattern
- Check → Confirm → Execute pattern
- Error recovery and rollback

### 4. Error Handling

- Schema validation errors
- Business logic violations
- Resource not found errors
- Service unavailable scenarios

## Extending Examples

### Adding a New Service

1. Create service class in `src/examples/`
2. Add manifest entry in `src/server/agent-manifest.json`
3. Implement endpoints in `src/server/server.py`
4. Test standalone before integration

### Modifying Existing Services

- Weather: Add more weather data (UV index, air quality)
- Booking: Add menu preview, dietary restrictions, reviews
- Calculator: Add more mathematical functions
- Echo: Add message transformation options

## Production Considerations

These are proof-of-concept examples. For production:

- Add authentication
- Implement rate limiting
- Use persistent storage (database)
- Add comprehensive logging
- Implement monitoring
- Add caching layers
- Handle edge cases
- Security hardening

See [SPECIFICATION.md](SPECIFICATION.md) for security guidelines.
