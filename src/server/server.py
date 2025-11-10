"""
WAW PoC Server
Implements the World Agent Web protocols for service discovery and invocation.
"""

from flask import Flask, jsonify, request
from datetime import datetime
import json
import os
import statistics
import sys

# Add examples directory to path for service imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../examples'))

from weather_service import WeatherService
from booking_service import BookingService

app = Flask(__name__)

# Initialize services
weather_service = WeatherService()
booking_service = BookingService()

# Path to manifest file
MANIFEST_PATH = os.path.join(os.path.dirname(__file__), 'agent-manifest.json')


# === DISCOVERY LAYER ===

@app.route('/agent-manifest.json', methods=['GET'])
def get_manifest():
    """
    Discovery endpoint - returns the agent manifest describing available capabilities.
    This is the entry point for agents to discover what this service can do.
    """
    try:
        with open(MANIFEST_PATH, 'r') as f:
            manifest = json.load(f)
        
        return jsonify(manifest), 200, {
            'Content-Type': 'application/json',
            'X-WAW-Version': '1.0'
        }
    except FileNotFoundError:
        return jsonify({
            'error': {
                'code': 'MANIFEST_NOT_FOUND',
                'message': 'Agent manifest not found'
            }
        }), 404
    except json.JSONDecodeError:
        return jsonify({
            'error': {
                'code': 'INVALID_MANIFEST',
                'message': 'Manifest file is not valid JSON'
            }
        }), 500


@app.route('/.well-known/agent-manifest.json', methods=['GET'])
def get_manifest_wellknown():
    """Alternative discovery location following .well-known convention"""
    return get_manifest()


# === SERVICE LAYER - Echo Service ===

@app.route('/api/agent/echo-service/echo', methods=['POST'])
def echo_service():
    """
    Echo service - returns the input message with metadata.
    Demonstrates basic query-type capability.
    """
    try:
        # Parse request
        data = request.get_json()
        
        if not data or 'params' not in data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request must contain "params" object'
                }
            }), 400
        
        params = data['params']
        
        # Validate input
        if 'message' not in params:
            return jsonify({
                'error': {
                    'code': 'MISSING_PARAMETER',
                    'message': 'Parameter "message" is required'
                }
            }), 400
        
        message = params['message']
        
        # Process
        result = {
            'echo': message,
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'length': len(message)
        }
        
        # Return response
        return jsonify({
            'result': result,
            'metadata': {
                'execution_time': 1,  # milliseconds
                'service_version': '1.0'
            }
        }), 200, {
            'Content-Type': 'application/json',
            'X-WAW-Version': '1.0',
            'X-WAW-Agent-Id': 'echo-service',
            'X-WAW-Capability-Id': 'echo'
        }
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': str(e)
            }
        }), 500


# === SERVICE LAYER - Calculator Service ===

@app.route('/api/agent/calculator-service/calculate', methods=['POST'])
def calculate_service():
    """
    Calculator service - evaluates mathematical expressions.
    Demonstrates action-type capability.
    """
    try:
        data = request.get_json()
        
        if not data or 'params' not in data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request must contain "params" object'
                }
            }), 400
        
        params = data['params']
        
        if 'expression' not in params:
            return jsonify({
                'error': {
                    'code': 'MISSING_PARAMETER',
                    'message': 'Parameter "expression" is required'
                }
            }), 400
        
        expression = params['expression']
        
        # Evaluate expression (safe evaluation - only allow numbers and operators)
        try:
            # Security: only allow safe characters
            allowed_chars = set('0123456789+-*/.()\t ')
            if not all(c in allowed_chars for c in expression):
                raise ValueError('Invalid characters in expression')
            
            result_value = eval(expression)
            
            result = {
                'result': float(result_value),
                'expression': expression
            }
            
            return jsonify({
                'result': result,
                'metadata': {
                    'execution_time': 2
                }
            }), 200, {
                'X-WAW-Version': '1.0',
                'X-WAW-Agent-Id': 'calculator-service',
                'X-WAW-Capability-Id': 'calculate'
            }
            
        except (ValueError, SyntaxError, ZeroDivisionError) as e:
            return jsonify({
                'error': {
                    'code': 'INVALID_EXPRESSION',
                    'message': f'Cannot evaluate expression: {str(e)}'
                }
            }), 400
            
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': str(e)
            }
        }), 500


@app.route('/api/agent/calculator-service/statistics', methods=['POST'])
def statistics_service():
    """
    Statistics service - calculates statistics for a list of numbers.
    """
    try:
        data = request.get_json()
        
        if not data or 'params' not in data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request must contain "params" object'
                }
            }), 400
        
        params = data['params']
        
        if 'numbers' not in params:
            return jsonify({
                'error': {
                    'code': 'MISSING_PARAMETER',
                    'message': 'Parameter "numbers" is required'
                }
            }), 400
        
        numbers = params['numbers']
        
        if not numbers or not isinstance(numbers, list):
            return jsonify({
                'error': {
                    'code': 'INVALID_PARAMETER',
                    'message': 'Parameter "numbers" must be a non-empty array'
                }
            }), 400
        
        # Calculate statistics
        result = {
            'mean': statistics.mean(numbers),
            'median': statistics.median(numbers),
            'min': min(numbers),
            'max': max(numbers),
            'count': len(numbers)
        }
        
        return jsonify({
            'result': result,
            'metadata': {
                'execution_time': 3
            }
        }), 200, {
            'X-WAW-Version': '1.0',
            'X-WAW-Agent-Id': 'calculator-service',
            'X-WAW-Capability-Id': 'statistics'
        }
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': str(e)
            }
        }), 500


# === SERVICE LAYER - Weather Service ===

@app.route('/api/agent/weather-service/current-weather', methods=['POST'])
def weather_current():
    """
    Weather service - get current weather for a city.
    Demonstrates integration with external APIs.
    """
    try:
        data = request.get_json()
        
        if not data or 'params' not in data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request must contain "params" object'
                }
            }), 400
        
        params = data['params']
        
        if 'city' not in params:
            return jsonify({
                'error': {
                    'code': 'MISSING_PARAMETER',
                    'message': 'Parameter "city" is required'
                }
            }), 400
        
        city = params['city']
        units = params.get('units', 'metric')
        
        # Get weather data
        try:
            weather_data = weather_service.get_current_weather(city, units)
            
            return jsonify({
                'result': weather_data,
                'metadata': {
                    'execution_time': 50,
                    'data_source': 'mock' if weather_data.get('_mock') else 'openweathermap'
                }
            }), 200, {
                'X-WAW-Version': '1.0',
                'X-WAW-Agent-Id': 'weather-service',
                'X-WAW-Capability-Id': 'current-weather'
            }
            
        except ValueError as e:
            return jsonify({
                'error': {
                    'code': 'CITY_NOT_FOUND',
                    'message': str(e)
                }
            }), 404
            
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': str(e)
            }
        }), 500


@app.route('/api/agent/weather-service/forecast', methods=['POST'])
def weather_forecast():
    """
    Weather service - get forecast for a city.
    """
    try:
        data = request.get_json()
        
        if not data or 'params' not in data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request must contain "params" object'
                }
            }), 400
        
        params = data['params']
        
        if 'city' not in params:
            return jsonify({
                'error': {
                    'code': 'MISSING_PARAMETER',
                    'message': 'Parameter "city" is required'
                }
            }), 400
        
        city = params['city']
        days = params.get('days', 3)
        units = params.get('units', 'metric')
        
        try:
            forecast_data = weather_service.get_forecast(city, days, units)
            
            return jsonify({
                'result': forecast_data,
                'metadata': {
                    'execution_time': 80
                }
            }), 200, {
                'X-WAW-Version': '1.0',
                'X-WAW-Agent-Id': 'weather-service',
                'X-WAW-Capability-Id': 'forecast'
            }
            
        except ValueError as e:
            return jsonify({
                'error': {
                    'code': 'INVALID_PARAMETER',
                    'message': str(e)
                }
            }), 400
            
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': str(e)
            }
        }), 500


# === SERVICE LAYER - Booking Service ===

@app.route('/api/agent/booking-service/search-restaurants', methods=['POST'])
def booking_search():
    """
    Booking service - search for restaurants.
    Demonstrates complex querying capabilities.
    """
    try:
        data = request.get_json()
        
        if not data or 'params' not in data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request must contain "params" object'
                }
            }), 400
        
        params = data['params']
        
        # Extract search parameters
        cuisine = params.get('cuisine')
        location = params.get('location')
        min_capacity = params.get('min_capacity')
        
        # Search restaurants
        restaurants = booking_service.search_restaurants(
            cuisine=cuisine,
            location=location,
            min_capacity=min_capacity
        )
        
        return jsonify({
            'result': {
                'restaurants': restaurants,
                'count': len(restaurants)
            },
            'metadata': {
                'execution_time': 25
            }
        }), 200, {
            'X-WAW-Version': '1.0',
            'X-WAW-Agent-Id': 'booking-service',
            'X-WAW-Capability-Id': 'search-restaurants'
        }
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': str(e)
            }
        }), 500


@app.route('/api/agent/booking-service/check-availability', methods=['POST'])
def booking_availability():
    """
    Booking service - check availability.
    """
    try:
        data = request.get_json()
        
        if not data or 'params' not in data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request must contain "params" object'
                }
            }), 400
        
        params = data['params']
        
        # Validate required parameters
        required = ['restaurant_name', 'date', 'time', 'party_size']
        for field in required:
            if field not in params:
                return jsonify({
                    'error': {
                        'code': 'MISSING_PARAMETER',
                        'message': f'Parameter "{field}" is required'
                    }
                }), 400
        
        try:
            availability = booking_service.check_availability(
                restaurant_name=params['restaurant_name'],
                date=params['date'],
                time=params['time'],
                party_size=params['party_size']
            )
            
            return jsonify({
                'result': availability,
                'metadata': {
                    'execution_time': 30
                }
            }), 200, {
                'X-WAW-Version': '1.0',
                'X-WAW-Agent-Id': 'booking-service',
                'X-WAW-Capability-Id': 'check-availability'
            }
            
        except ValueError as e:
            return jsonify({
                'error': {
                    'code': 'RESTAURANT_NOT_FOUND',
                    'message': str(e)
                }
            }), 404
            
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': str(e)
            }
        }), 500


@app.route('/api/agent/booking-service/create-booking', methods=['POST'])
def booking_create():
    """
    Booking service - create a new booking.
    Demonstrates stateful operations.
    """
    try:
        data = request.get_json()
        
        if not data or 'params' not in data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request must contain "params" object'
                }
            }), 400
        
        params = data['params']
        
        # Validate required parameters
        required = ['restaurant_name', 'date', 'time', 'party_size', 'customer_name', 'customer_phone']
        for field in required:
            if field not in params:
                return jsonify({
                    'error': {
                        'code': 'MISSING_PARAMETER',
                        'message': f'Parameter "{field}" is required'
                    }
                }), 400
        
        try:
            booking = booking_service.create_booking(
                restaurant_name=params['restaurant_name'],
                date=params['date'],
                time=params['time'],
                party_size=params['party_size'],
                customer_name=params['customer_name'],
                customer_phone=params['customer_phone'],
                special_requests=params.get('special_requests')
            )
            
            return jsonify({
                'result': booking,
                'metadata': {
                    'execution_time': 120
                }
            }), 201, {
                'X-WAW-Version': '1.0',
                'X-WAW-Agent-Id': 'booking-service',
                'X-WAW-Capability-Id': 'create-booking'
            }
            
        except ValueError as e:
            return jsonify({
                'error': {
                    'code': 'BOOKING_FAILED',
                    'message': str(e)
                }
            }), 400
            
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': str(e)
            }
        }), 500


@app.route('/api/agent/booking-service/cancel-booking', methods=['POST'])
def booking_cancel():
    """
    Booking service - cancel a booking.
    """
    try:
        data = request.get_json()
        
        if not data or 'params' not in data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request must contain "params" object'
                }
            }), 400
        
        params = data['params']
        
        # Validate required parameters
        required = ['restaurant_name', 'booking_id']
        for field in required:
            if field not in params:
                return jsonify({
                    'error': {
                        'code': 'MISSING_PARAMETER',
                        'message': f'Parameter "{field}" is required'
                    }
                }), 400
        
        try:
            cancellation = booking_service.cancel_booking(
                restaurant_name=params['restaurant_name'],
                booking_id=params['booking_id']
            )
            
            return jsonify({
                'result': cancellation,
                'metadata': {
                    'execution_time': 45
                }
            }), 200, {
                'X-WAW-Version': '1.0',
                'X-WAW-Agent-Id': 'booking-service',
                'X-WAW-Capability-Id': 'cancel-booking'
            }
            
        except ValueError as e:
            return jsonify({
                'error': {
                    'code': 'BOOKING_NOT_FOUND',
                    'message': str(e)
                }
            }), 404
            
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': str(e)
            }
        }), 500


# === HEALTH CHECK ===

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'WAW PoC Server',
        'version': '1.0'
    }), 200


# === ERROR HANDLERS ===

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': {
            'code': 'NOT_FOUND',
            'message': 'Endpoint not found'
        }
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'error': {
            'code': 'METHOD_NOT_ALLOWED',
            'message': 'HTTP method not allowed for this endpoint'
        }
    }), 405


if __name__ == '__main__':
    print("=" * 60)
    print("WAW PoC Server Starting")
    print("=" * 60)
    print(f"Manifest available at: http://localhost:5000/agent-manifest.json")
    print(f"Services ready at: http://localhost:5000/api/agent/...")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)
