"""
Weather Service for WAW PoC
Demonstrates integration with external APIs (OpenWeatherMap)
"""

import os
from datetime import datetime
from typing import Dict, Any

# Mock data for when API key is not available
MOCK_WEATHER_DATA = {
    "london": {
        "city": "London",
        "country": "GB",
        "temperature": 15.5,
        "feels_like": 13.2,
        "humidity": 72,
        "pressure": 1013,
        "description": "partly cloudy",
        "wind_speed": 4.5,
        "wind_direction": "NW"
    },
    "new york": {
        "city": "New York",
        "country": "US",
        "temperature": 22.3,
        "feels_like": 21.8,
        "humidity": 65,
        "pressure": 1015,
        "description": "clear sky",
        "wind_speed": 3.2,
        "wind_direction": "W"
    },
    "tokyo": {
        "city": "Tokyo",
        "country": "JP",
        "temperature": 18.7,
        "feels_like": 17.9,
        "humidity": 68,
        "pressure": 1012,
        "description": "light rain",
        "wind_speed": 2.8,
        "wind_direction": "E"
    },
    "paris": {
        "city": "Paris",
        "country": "FR",
        "temperature": 16.2,
        "feels_like": 15.1,
        "humidity": 70,
        "pressure": 1014,
        "description": "overcast clouds",
        "wind_speed": 3.8,
        "wind_direction": "SW"
    },
    "sydney": {
        "city": "Sydney",
        "country": "AU",
        "temperature": 24.5,
        "feels_like": 23.8,
        "humidity": 60,
        "pressure": 1016,
        "description": "sunny",
        "wind_speed": 5.2,
        "wind_direction": "NE"
    },
    "milan": {  
        "city": "Milan",
        "country": "IT",
        "temperature": 18.5,
        "feels_like": 17.2,
        "humidity": 65,
        "pressure": 1015,
        "description": "partly cloudy",
        "wind_speed": 3.5,
        "wind_direction": "NE"
    },
    "rome": {
        "city": "Rome",
        "country": "IT",
        "temperature": 22.5,
        "feels_like": 21.8,
        "humidity": 58,
        "pressure": 1016,
        "description": "clear sky",
        "wind_speed": 2.8,
        "wind_direction": "W"
    },
    "berlin": {
        "city": "Berlin",
        "country": "DE",
        "temperature": 14.2,
        "feels_like": 12.8,
        "humidity": 68,
        "pressure": 1012,
        "description": "light rain",
        "wind_speed": 4.2,
        "wind_direction": "NW"
    },
    "madrid": {
        "city": "Madrid",
        "country": "ES",
        "temperature": 20.8,
        "feels_like": 19.5,
        "humidity": 55,
        "pressure": 1018,
        "description": "sunny",
        "wind_speed": 3.2,
        "wind_direction": "S"
    },
    "barcelona": {
        "city": "Barcelona",
        "country": "ES",
        "temperature": 21.5,
        "feels_like": 20.8,
        "humidity": 62,
        "pressure": 1015,
        "description": "partly cloudy",
        "wind_speed": 3.8,
        "wind_direction": "E"
    },
    "amsterdam": {
        "city": "Amsterdam",
        "country": "NL",
        "temperature": 12.5,
        "feels_like": 11.2,
        "humidity": 75,
        "pressure": 1010,
        "description": "overcast clouds",
        "wind_speed": 5.5,
        "wind_direction": "W"
    },
    "vienna": {
        "city": "Vienna",
        "country": "AT",
        "temperature": 16.8,
        "feels_like": 15.5,
        "humidity": 65,
        "pressure": 1014,
        "description": "partly cloudy",
        "wind_speed": 3.5,
        "wind_direction": "NE"
    },
    "lisbon": {
        "city": "Lisbon",
        "country": "PT",
        "temperature": 23.2,
        "feels_like": 22.5,
        "humidity": 60,
        "pressure": 1019,
        "description": "clear sky",
        "wind_speed": 4.0,
        "wind_direction": "NW"
    },
    "munich": {
        "city": "Munich",
        "country": "DE",
        "temperature": 15.5,
        "feels_like": 14.2,
        "humidity": 70,
        "pressure": 1013,
        "description": "light rain",
        "wind_speed": 3.8,
        "wind_direction": "W"
    },
    "dublin": {
        "city": "Dublin",
        "country": "IE",
        "temperature": 13.8,
        "feels_like": 12.5,
        "humidity": 78,
        "pressure": 1008,
        "description": "light rain",
        "wind_speed": 6.2,
        "wind_direction": "SW"
    },
    "zurich": {
        "city": "Zurich",
        "country": "CH",
        "temperature": 14.5,
        "feels_like": 13.2,
        "humidity": 68,
        "pressure": 1015,
        "description": "partly cloudy",
        "wind_speed": 2.5,
        "wind_direction": "N"
    }
}


class WeatherService:
    """
    Weather information service using OpenWeatherMap API
    Falls back to mock data if API key is not configured
    """
    
    def __init__(self):
        self.api_key = os.environ.get('OPENWEATHERMAP_API_KEY')
        self.use_real_api = self.api_key is not None
        
        if not self.use_real_api:
            print("⚠️  No OpenWeatherMap API key found. Using mock data.")
            print("   Set OPENWEATHERMAP_API_KEY environment variable for real data.")
    
    def get_current_weather(self, city: str, units: str = "metric") -> Dict[str, Any]:
        """
        Get current weather for a city.
        
        Args:
            city: City name (e.g., "London", "New York")
            units: Temperature units ("metric" or "imperial")
            
        Returns:
            Weather data dictionary
            
        Raises:
            ValueError: If city not found
        """
        if self.use_real_api:
            return self._get_real_weather(city, units)
        else:
            return self._get_mock_weather(city, units)
    
    def _get_real_weather(self, city: str, units: str) -> Dict[str, Any]:
        """Get weather from OpenWeatherMap API"""
        import requests
        
        try:
            url = "http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': city,
                'appid': self.api_key,
                'units': units
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 404:
                raise ValueError(f"City '{city}' not found")
            
            response.raise_for_status()
            data = response.json()
            
            # Transform to our standard format
            return {
                "city": data['name'],
                "country": data['sys']['country'],
                "temperature": round(data['main']['temp'], 1),
                "feels_like": round(data['main']['feels_like'], 1),
                "humidity": data['main']['humidity'],
                "pressure": data['main']['pressure'],
                "description": data['weather'][0]['description'],
                "wind_speed": round(data['wind']['speed'], 1),
                "wind_direction": self._degrees_to_direction(data['wind'].get('deg', 0)),
                "timestamp": datetime.utcnow().isoformat() + 'Z',
                "units": units
            }
            
        except requests.RequestException as e:
            raise ValueError(f"Failed to fetch weather data: {str(e)}")
    
    def _get_mock_weather(self, city: str, units: str) -> Dict[str, Any]:
        """Get mock weather data for testing"""
        city_lower = city.lower()
        
        if city_lower not in MOCK_WEATHER_DATA:
            raise ValueError(
                f"City '{city}' not found. Available cities: {', '.join(MOCK_WEATHER_DATA.keys())}"
            )
        
        data = MOCK_WEATHER_DATA[city_lower].copy()
        data['timestamp'] = datetime.utcnow().isoformat() + 'Z'
        data['units'] = units
        data['_mock'] = True  # Indicate this is mock data
        
        # Convert temperature if imperial
        if units == "imperial":
            data['temperature'] = round(data['temperature'] * 9/5 + 32, 1)
            data['feels_like'] = round(data['feels_like'] * 9/5 + 32, 1)
        
        return data
    
    def get_forecast(self, city: str, days: int = 3, units: str = "metric") -> Dict[str, Any]:
        """
        Get weather forecast for a city.
        
        Args:
            city: City name
            days: Number of days (1-5)
            units: Temperature units
            
        Returns:
            Forecast data
        """
        if days < 1 or days > 5:
            raise ValueError("Days must be between 1 and 5")
        
        # For PoC, return mock forecast data
        current = self.get_current_weather(city, units)
        
        forecast = []
        for i in range(days):
            forecast.append({
                "date": f"2025-11-{str(2+i).zfill(2)}",
                "temperature_high": round(current['temperature'] + (i * 1.5), 1),
                "temperature_low": round(current['temperature'] - (i * 0.5), 1),
                "description": current['description'],
                "precipitation_chance": min(20 + (i * 10), 60)
            })
        
        return {
            "city": current['city'],
            "country": current['country'],
            "forecast": forecast,
            "units": units
        }
    
    @staticmethod
    def _degrees_to_direction(degrees: float) -> str:
        """Convert wind degrees to cardinal direction"""
        directions = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
        idx = int((degrees + 22.5) / 45) % 8
        return directions[idx]


# Example usage
if __name__ == '__main__':
    service = WeatherService()
    
    # Test current weather
    print("Testing Weather Service:")
    print("-" * 60)
    
    for city in ["London", "New York", "Tokyo"]:
        try:
            weather = service.get_current_weather(city)
            print(f"\n{weather['city']}, {weather['country']}:")
            print(f"  Temperature: {weather['temperature']}°C (feels like {weather['feels_like']}°C)")
            print(f"  Conditions: {weather['description']}")
            print(f"  Humidity: {weather['humidity']}%")
            print(f"  Wind: {weather['wind_speed']} m/s {weather['wind_direction']}")
        except ValueError as e:
            print(f"\n❌ {city}: {e}")
    
    # Test forecast
    print("\n" + "=" * 60)
    print("3-Day Forecast for London:")
    print("-" * 60)
    
    forecast = service.get_forecast("London", days=3)
    for day in forecast['forecast']:
        print(f"{day['date']}: {day['temperature_low']}-{day['temperature_high']}°C, {day['description']}")
