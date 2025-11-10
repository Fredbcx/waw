"""
Restaurant Booking Service for WAW PoC
Demonstrates stateful operations and complex business logic
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import uuid
import random


class Restaurant:
    """Represents a restaurant with availability and bookings"""
    
    def __init__(self, name: str, cuisine: str, capacity: int, location: str):
        self.name = name
        self.cuisine = cuisine
        self.capacity = capacity
        self.location = location
        self.tables = self._generate_tables(capacity)
        self.bookings: Dict[str, Dict] = {}  # booking_id -> booking
    
    def _generate_tables(self, capacity: int) -> List[Dict]:
        """Generate tables based on capacity"""
        tables = []
        table_id = 1
        
        # Mix of table sizes
        while capacity > 0:
            if capacity >= 4 and random.random() > 0.5:
                size = 4
            elif capacity >= 2:
                size = 2
            else:
                size = capacity
            
            tables.append({
                'id': table_id,
                'size': size,
                'location': random.choice(['window', 'indoor', 'patio'])
            })
            capacity -= size
            table_id += 1
        
        return tables
    
    def get_availability(self, date: str, time: str, party_size: int) -> Dict[str, Any]:
        """Check availability for a specific date/time"""
        # For PoC, simulate availability
        datetime_str = f"{date} {time}"
        
        # Count bookings for this slot
        bookings_count = sum(
            1 for b in self.bookings.values()
            if b['date'] == date and b['time'] == time
        )
        
        available_capacity = self.capacity - (bookings_count * 2)  # Assume avg 2 people/booking
        
        return {
            'available': available_capacity >= party_size,
            'capacity': self.capacity,
            'booked': bookings_count,
            'available_tables': len([t for t in self.tables if t['size'] >= party_size])
        }
    
    def create_booking(
        self,
        date: str,
        time: str,
        party_size: int,
        customer_name: str,
        customer_phone: str,
        special_requests: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new booking"""
        
        # Check availability
        availability = self.get_availability(date, time, party_size)
        if not availability['available']:
            raise ValueError(f"No availability for {party_size} people at {time} on {date}")
        
        # Generate booking ID
        booking_id = str(uuid.uuid4())[:8].upper()
        
        # Find suitable table
        suitable_tables = [t for t in self.tables if t['size'] >= party_size]
        if not suitable_tables:
            raise ValueError(f"No table available for party size {party_size}")
        
        table = suitable_tables[0]
        
        # Create booking
        booking = {
            'booking_id': booking_id,
            'restaurant': self.name,
            'date': date,
            'time': time,
            'party_size': party_size,
            'customer_name': customer_name,
            'customer_phone': customer_phone,
            'special_requests': special_requests,
            'table_number': table['id'],
            'table_location': table['location'],
            'status': 'confirmed',
            'created_at': datetime.utcnow().isoformat() + 'Z'
        }
        
        self.bookings[booking_id] = booking
        
        return booking
    
    def get_booking(self, booking_id: str) -> Optional[Dict]:
        """Retrieve a booking by ID"""
        return self.bookings.get(booking_id)
    
    def cancel_booking(self, booking_id: str) -> bool:
        """Cancel a booking"""
        if booking_id in self.bookings:
            self.bookings[booking_id]['status'] = 'cancelled'
            return True
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert restaurant to dictionary"""
        return {
            'name': self.name,
            'cuisine': self.cuisine,
            'capacity': self.capacity,
            'location': self.location,
            'total_tables': len(self.tables),
            'total_bookings': len([b for b in self.bookings.values() if b['status'] == 'confirmed'])
        }


class BookingService:
    """
    Restaurant booking service managing multiple restaurants
    """
    
    def __init__(self):
        self.restaurants: Dict[str, Restaurant] = {}
        self._initialize_restaurants()
    
    def _initialize_restaurants(self):
        """Initialize sample restaurants"""
        restaurants_data = [
            {
                'name': 'La Bella Vita',
                'cuisine': 'Italian',
                'capacity': 50,
                'location': 'Downtown'
            },
            {
                'name': 'Sakura Sushi',
                'cuisine': 'Japanese',
                'capacity': 30,
                'location': 'Midtown'
            },
            {
                'name': 'Le Bistro',
                'cuisine': 'French',
                'capacity': 40,
                'location': 'Westside'
            },
            {
                'name': 'Taj Palace',
                'cuisine': 'Indian',
                'capacity': 60,
                'location': 'Eastside'
            },
            {
                'name': 'The Steakhouse',
                'cuisine': 'American',
                'capacity': 45,
                'location': 'Downtown'
            },
            {
            'name': 'Osteria Romana',
            'cuisine': 'Italian',
            'capacity': 55,
            'location': 'Downtown'
        },
        {
            'name': 'Pizzeria Napoli',
            'cuisine': 'Italian',
            'capacity': 40,
            'location': 'Midtown'
        },
        {
            'name': 'Trattoria Toscana',
            'cuisine': 'Italian',
            'capacity': 35,
            'location': 'Westside'
        },
        {
            'name': 'El Tapas Bar',
            'cuisine': 'Spanish',
            'capacity': 30,
            'location': 'Downtown'
        },
        {
            'name': 'Casa Barcelona',
            'cuisine': 'Spanish',
            'capacity': 45,
            'location': 'Midtown'
        },
        {
            'name': 'Sushi Master',
            'cuisine': 'Japanese',
            'capacity': 35,
            'location': 'Downtown'
        },
        {
            'name': 'Tokyo Ramen',
            'cuisine': 'Japanese',
            'capacity': 25,
            'location': 'Eastside'
        },
        {
            'name': 'Le Gourmet',
            'cuisine': 'French',
            'capacity': 50,
            'location': 'Downtown'
        },
        {
            'name': 'Brasserie Paris',
            'cuisine': 'French',
            'capacity': 42,
            'location': 'Midtown'
        },
        {
            'name': 'Spice Garden',
            'cuisine': 'Indian',
            'capacity': 55,
            'location': 'Midtown'
        },
        {
            'name': 'Mumbai Palace',
            'cuisine': 'Indian',
            'capacity': 48,
            'location': 'Westside'
        },
        {
            'name': 'Dragon Wok',
            'cuisine': 'Chinese',
            'capacity': 60,
            'location': 'Downtown'
        },
        {
            'name': 'Beijing Garden',
            'cuisine': 'Chinese',
            'capacity': 45,
            'location': 'Eastside'
        },
        {
            'name': 'Thai Lotus',
            'cuisine': 'Thai',
            'capacity': 38,
            'location': 'Midtown'
        },
        {
            'name': 'Seoul Kitchen',
            'cuisine': 'Korean',
            'capacity': 42,
            'location': 'Downtown'
        },
        {
            'name': 'Burger Palace',
            'cuisine': 'American',
            'capacity': 65,
            'location': 'Westside'
        },
        {
            'name': 'BBQ Smokehouse',
            'cuisine': 'American',
            'capacity': 50,
            'location': 'Eastside'
        },
        {
            'name': 'Greek Taverna',
            'cuisine': 'Greek',
            'capacity': 40,
            'location': 'Midtown'
        },
        {
            'name': 'Istanbul Kebab',
            'cuisine': 'Turkish',
            'capacity': 35,
            'location': 'Downtown'
        },
        {
            'name': 'Vegan Paradise',
            'cuisine': 'Vegetarian',
            'capacity': 30,
            'location': 'Midtown'
        }
        ]
        
        for data in restaurants_data:
            restaurant = Restaurant(**data)
            self.restaurants[data['name'].lower().replace(' ', '-')] = restaurant
    
    def search_restaurants(
        self,
        cuisine: Optional[str] = None,
        location: Optional[str] = None,
        min_capacity: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for restaurants based on criteria
        
        Args:
            cuisine: Filter by cuisine type
            location: Filter by location
            min_capacity: Minimum capacity required
            
        Returns:
            List of matching restaurants
        """
        results = []
        
        for restaurant in self.restaurants.values():
            # Apply filters
            if cuisine and restaurant.cuisine.lower() != cuisine.lower():
                continue
            if location and restaurant.location.lower() != location.lower():
                continue
            if min_capacity and restaurant.capacity < min_capacity:
                continue
            
            results.append(restaurant.to_dict())
        
        return results
    
    def check_availability(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int
    ) -> Dict[str, Any]:
        """
        Check availability at a specific restaurant
        
        Args:
            restaurant_name: Restaurant identifier
            date: Date (YYYY-MM-DD)
            time: Time (HH:MM)
            party_size: Number of people
            
        Returns:
            Availability information
        """
        restaurant = self._get_restaurant(restaurant_name)
        
        availability = restaurant.get_availability(date, time, party_size)
        availability['restaurant'] = restaurant.name
        availability['date'] = date
        availability['time'] = time
        availability['party_size'] = party_size
        
        return availability
    
    def create_booking(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int,
        customer_name: str,
        customer_phone: str,
        special_requests: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new restaurant booking
        
        Args:
            restaurant_name: Restaurant identifier
            date: Date (YYYY-MM-DD)
            time: Time (HH:MM)
            party_size: Number of people
            customer_name: Customer name
            customer_phone: Customer phone
            special_requests: Special requests/notes
            
        Returns:
            Booking confirmation
        """
        restaurant = self._get_restaurant(restaurant_name)
        
        # Validate date
        try:
            booking_date = datetime.strptime(date, '%Y-%m-%d')
            if booking_date.date() < datetime.now().date():
                raise ValueError("Cannot book in the past")
        except ValueError as e:
            raise ValueError(f"Invalid date format. Use YYYY-MM-DD: {str(e)}")
        
        # Validate time
        try:
            booking_time = datetime.strptime(time, '%H:%M')
        except ValueError:
            raise ValueError("Invalid time format. Use HH:MM")
        
        # Validate party size
        if party_size < 1:
            raise ValueError("Party size must be at least 1")
        if party_size > 20:
            raise ValueError("Party size cannot exceed 20. Please call for large groups.")
        
        # Create booking
        booking = restaurant.create_booking(
            date=date,
            time=time,
            party_size=party_size,
            customer_name=customer_name,
            customer_phone=customer_phone,
            special_requests=special_requests
        )
        
        return booking
    
    def get_booking(self, restaurant_name: str, booking_id: str) -> Dict[str, Any]:
        """
        Retrieve booking information
        
        Args:
            restaurant_name: Restaurant identifier
            booking_id: Booking ID
            
        Returns:
            Booking details
        """
        restaurant = self._get_restaurant(restaurant_name)
        
        booking = restaurant.get_booking(booking_id)
        if not booking:
            raise ValueError(f"Booking {booking_id} not found")
        
        return booking
    
    def cancel_booking(self, restaurant_name: str, booking_id: str) -> Dict[str, Any]:
        """
        Cancel a booking
        
        Args:
            restaurant_name: Restaurant identifier
            booking_id: Booking ID
            
        Returns:
            Cancellation confirmation
        """
        restaurant = self._get_restaurant(restaurant_name)
        
        success = restaurant.cancel_booking(booking_id)
        
        if not success:
            raise ValueError(f"Booking {booking_id} not found")
        
        return {
            'booking_id': booking_id,
            'restaurant': restaurant.name,
            'status': 'cancelled',
            'cancelled_at': datetime.utcnow().isoformat() + 'Z'
        }
    
    def _get_restaurant(self, restaurant_name: str) -> Restaurant:
        """Get restaurant by name"""
        restaurant_key = restaurant_name.lower().replace(' ', '-')
        
        if restaurant_key not in self.restaurants:
            available = ', '.join(r.name for r in self.restaurants.values())
            raise ValueError(
                f"Restaurant '{restaurant_name}' not found. "
                f"Available: {available}"
            )
        
        return self.restaurants[restaurant_key]


# Example usage
if __name__ == '__main__':
    service = BookingService()
    
    print("Testing Booking Service:")
    print("=" * 70)
    
    # Search restaurants
    print("\n1. Searching for Italian restaurants:")
    print("-" * 70)
    results = service.search_restaurants(cuisine="Italian")
    for r in results:
        print(f"  • {r['name']} - {r['cuisine']} ({r['capacity']} seats) - {r['location']}")
    
    # Check availability
    print("\n2. Checking availability:")
    print("-" * 70)
    availability = service.check_availability(
        restaurant_name="la-bella-vita",
        date="2025-11-05",
        time="19:00",
        party_size=4
    )
    print(f"  Restaurant: {availability['restaurant']}")
    print(f"  Available: {availability['available']}")
    print(f"  Available tables: {availability['available_tables']}")
    
    # Create booking
    print("\n3. Creating booking:")
    print("-" * 70)
    try:
        booking = service.create_booking(
            restaurant_name="la-bella-vita",
            date="2025-11-05",
            time="19:00",
            party_size=4,
            customer_name="John Doe",
            customer_phone="+1-555-1234",
            special_requests="Window table if possible"
        )
        print(f"  ✅ Booking confirmed!")
        print(f"  Booking ID: {booking['booking_id']}")
        print(f"  Table: #{booking['table_number']} ({booking['table_location']})")
        print(f"  Date/Time: {booking['date']} at {booking['time']}")
    except ValueError as e:
        print(f"  ❌ {e}")
    
    # Retrieve booking
    print("\n4. Retrieving booking:")
    print("-" * 70)
    retrieved = service.get_booking("la-bella-vita", booking['booking_id'])
    print(f"  Status: {retrieved['status']}")
    print(f"  Customer: {retrieved['customer_name']}")
    
    # Cancel booking
    print("\n5. Cancelling booking:")
    print("-" * 70)
    cancellation = service.cancel_booking("la-bella-vita", booking['booking_id'])
    print(f"  ✅ Booking {cancellation['booking_id']} cancelled")
    print(f"  Cancelled at: {cancellation['cancelled_at']}")
