#!/usr/bin/env python3
"""
WAW PoC - Enhanced Client Demo
Demonstrates the new Weather and Booking services
"""

import sys
import os

# Add client directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../client'))

from client import WAWClient


def demo_weather_service(client: WAWClient, manifest: dict):
    """Demo weather service capabilities"""
    print("\n" + "=" * 70)
    print("WEATHER SERVICE DEMONSTRATION")
    print("=" * 70)
    
    weather_agent = client.find_agent_by_id(manifest, 'weather-service')
    if not weather_agent:
        print("❌ Weather service not found in manifest")
        return
    
    print(f"\n🌤️  {weather_agent['name']}")
    print(f"Description: {weather_agent['description']}")
    print(f"Capabilities: {len(weather_agent['capabilities'])}")
    
    # Test 1: Current weather
    print("\n" + "-" * 70)
    print("TEST 1: Current Weather for London")
    print("-" * 70)
    
    response = client.invoke_capability(
        agent=weather_agent,
        capability_id='current-weather',
        params={
            'city': 'London',
            'units': 'metric'
        }
    )
    
    if 'result' in response:
        result = response['result']
        print(f"\n📍 {result['city']}, {result['country']}")
        print(f"🌡️  Temperature: {result['temperature']}°C (feels like {result['feels_like']}°C)")
        print(f"☁️  Conditions: {result['description']}")
        print(f"💧 Humidity: {result['humidity']}%")
        print(f"💨 Wind: {result['wind_speed']} m/s {result['wind_direction']}")
        print(f"📊 Pressure: {result['pressure']} hPa")
        
        if result.get('_mock'):
            print(f"\n⚠️  Note: Using mock data (set OPENWEATHERMAP_API_KEY for real data)")
    else:
        print(f"\n❌ Error: {response['error']['message']}")
    
    # Test 2: Weather forecast
    print("\n" + "-" * 70)
    print("TEST 2: 3-Day Forecast for Tokyo")
    print("-" * 70)
    
    response = client.invoke_capability(
        agent=weather_agent,
        capability_id='forecast',
        params={
            'city': 'Tokyo',
            'days': 3,
            'units': 'metric'
        }
    )
    
    if 'result' in response:
        result = response['result']
        print(f"\n📍 {result['city']}, {result['country']}")
        print(f"\n3-Day Forecast:")
        for day in result['forecast']:
            print(f"  {day['date']}: {day['temperature_low']}-{day['temperature_high']}°C")
            print(f"    {day['description']}, {day['precipitation_chance']}% rain chance")
    else:
        print(f"\n❌ Error: {response['error']['message']}")
    
    # Test 3: Error handling - invalid city
    print("\n" + "-" * 70)
    print("TEST 3: Error Handling (Invalid City)")
    print("-" * 70)
    
    response = client.invoke_capability(
        agent=weather_agent,
        capability_id='current-weather',
        params={
            'city': 'NonexistentCity12345'
        }
    )
    
    if 'error' in response:
        print(f"\n✅ Error correctly returned:")
        print(f"   Code: {response['error']['code']}")
        print(f"   Message: {response['error']['message']}")
    else:
        print(f"\n⚠️  Expected error but got result")


def demo_booking_service(client: WAWClient, manifest: dict):
    """Demo booking service capabilities"""
    print("\n" + "=" * 70)
    print("BOOKING SERVICE DEMONSTRATION")
    print("=" * 70)
    
    booking_agent = client.find_agent_by_id(manifest, 'booking-service')
    if not booking_agent:
        print("❌ Booking service not found in manifest")
        return
    
    print(f"\n🍽️  {booking_agent['name']}")
    print(f"Description: {booking_agent['description']}")
    print(f"Capabilities: {len(booking_agent['capabilities'])}")
    
    # Test 1: Search restaurants
    print("\n" + "-" * 70)
    print("TEST 1: Search Italian Restaurants")
    print("-" * 70)
    
    response = client.invoke_capability(
        agent=booking_agent,
        capability_id='search-restaurants',
        params={
            'cuisine': 'Italian'
        }
    )
    
    if 'result' in response:
        result = response['result']
        print(f"\nFound {result['count']} restaurant(s):")
        for r in result['restaurants']:
            print(f"  • {r['name']}")
            print(f"    Cuisine: {r['cuisine']}, Capacity: {r['capacity']}, Location: {r['location']}")
        
        # Save first restaurant for next tests
        selected_restaurant = None
        if result['restaurants']:
            selected_restaurant = result['restaurants'][0]['name']
    else:
        print(f"\n❌ Error: {response['error']['message']}")
        return
    
    if not selected_restaurant:
        print("\n⚠️  No restaurants found, cannot continue demo")
        return
    
    # Test 2: Check availability
    print("\n" + "-" * 70)
    print(f"TEST 2: Check Availability at {selected_restaurant}")
    print("-" * 70)
    
    # Convert restaurant name to identifier format
    restaurant_id = selected_restaurant.lower().replace(' ', '-')
    
    response = client.invoke_capability(
        agent=booking_agent,
        capability_id='check-availability',
        params={
            'restaurant_name': restaurant_id,
            'date': '2025-11-05',
            'time': '19:00',
            'party_size': 4
        }
    )
    
    if 'result' in response:
        result = response['result']
        print(f"\n📅 Date: {result['date']} at {result['time']}")
        print(f"👥 Party size: {result['party_size']}")
        print(f"✅ Available: {'Yes' if result['available'] else 'No'}")
        print(f"🪑 Available tables: {result.get('available_tables', 'N/A')}")
        
        is_available = result['available']
    else:
        print(f"\n❌ Error: {response['error']['message']}")
        return
    
    # Test 3: Create booking (only if available)
    if is_available:
        print("\n" + "-" * 70)
        print(f"TEST 3: Create Booking at {selected_restaurant}")
        print("-" * 70)
        
        response = client.invoke_capability(
            agent=booking_agent,
            capability_id='create-booking',
            params={
                'restaurant_name': restaurant_id,
                'date': '2025-11-05',
                'time': '19:00',
                'party_size': 4,
                'customer_name': 'Alice Johnson',
                'customer_phone': '+1-555-9876',
                'special_requests': 'Vegetarian options preferred'
            }
        )
        
        if 'result' in response:
            result = response['result']
            print(f"\n🎉 Booking Confirmed!")
            print(f"   Booking ID: {result['booking_id']}")
            print(f"   Restaurant: {result['restaurant']}")
            print(f"   Date/Time: {result['date']} at {result['time']}")
            print(f"   Party size: {result['party_size']}")
            print(f"   Customer: {result['customer_name']}")
            print(f"   Table: #{result['table_number']} ({result.get('table_location', 'N/A')})")
            print(f"   Status: {result['status']}")
            
            booking_id = result['booking_id']
            
            # Test 4: Cancel booking
            print("\n" + "-" * 70)
            print(f"TEST 4: Cancel Booking {booking_id}")
            print("-" * 70)
            
            response = client.invoke_capability(
                agent=booking_agent,
                capability_id='cancel-booking',
                params={
                    'restaurant_name': restaurant_id,
                    'booking_id': booking_id
                }
            )
            
            if 'result' in response:
                result = response['result']
                print(f"\n✅ Booking cancelled successfully")
                print(f"   Booking ID: {result['booking_id']}")
                print(f"   Status: {result['status']}")
                print(f"   Cancelled at: {result['cancelled_at']}")
            else:
                print(f"\n❌ Error: {response['error']['message']}")
        else:
            print(f"\n❌ Booking failed: {response['error']['message']}")
    else:
        print("\n⚠️  Skipping booking creation test (no availability)")
    
    # Test 5: Search with multiple filters
    print("\n" + "-" * 70)
    print("TEST 5: Complex Search (Location + Capacity)")
    print("-" * 70)
    
    response = client.invoke_capability(
        agent=booking_agent,
        capability_id='search-restaurants',
        params={
            'location': 'Downtown',
            'min_capacity': 40
        }
    )
    
    if 'result' in response:
        result = response['result']
        print(f"\nFound {result['count']} restaurant(s) in Downtown with capacity ≥ 40:")
        for r in result['restaurants']:
            print(f"  • {r['name']} - {r['cuisine']}, {r['capacity']} seats")
    else:
        print(f"\n❌ Error: {response['error']['message']}")


def main():
    """Main demo function"""
    print("\n" + "=" * 70)
    print("WAW ENHANCED CLIENT DEMO")
    print("Testing Weather and Booking Services")
    print("=" * 70)
    
    # Initialize client
    schema_path = os.path.join(
        os.path.dirname(__file__),
        '../schemas/manifest-schema.json'
    )
    client = WAWClient(schema_path=schema_path)
    
    # Service URL
    base_url = "http://localhost:5000"
    
    # Discover manifest
    print("\n📋 Discovering services...")
    manifest = client.discover_manifest(base_url, validate_schema=True)
    
    if not manifest:
        print("❌ Failed to discover manifest. Is the server running?")
        print("\nStart the server with:")
        print("  cd server && python server.py")
        return 1
    
    print(f"✅ Manifest discovered: {len(manifest['agents'])} agents available")
    
    # Demo weather service
    demo_weather_service(client, manifest)
    
    # Demo booking service
    demo_booking_service(client, manifest)
    
    # Summary
    print("\n" + "=" * 70)
    print("DEMO COMPLETE")
    print("=" * 70)
    print("\n✅ Demonstrated:")
    print("   • Weather service: Current conditions + forecasts")
    print("   • Booking service: Search, availability, booking, cancellation")
    print("   • Error handling: Invalid inputs and edge cases")
    print("   • Complex queries: Multiple filters and constraints")
    print("   • Stateful operations: Creating and cancelling bookings")
    print("\n🎯 Key Takeaways:")
    print("   • WAW protocols works with both query and action capabilities")
    print("   • External API integration is straightforward")
    print("   • State management works well for transactional services")
    print("   • Error handling is consistent across services")
    print("=" * 70 + "\n")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
