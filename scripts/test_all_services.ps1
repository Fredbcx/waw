# Test WAW Services
# Usage: .\test_all_services.ps1 [-BaseUrl "https://your-server.com"]

param(
    [string]$BaseUrl = "https://web-production-73c2.up.railway.app"
)

Write-Host "=== Testing WAW Services ===" -ForegroundColor Green
Write-Host "Base URL: $BaseUrl`n" -ForegroundColor Cyan

# 1. Echo
Write-Host "1. Testing Echo Service..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BaseUrl/api/agent/echo-service/echo" `
        -Method POST -ContentType "application/json" `
        -Body '{"params": {"message": "Test from PowerShell"}}'
    Write-Host "   ✓ Echo: $($response.result.echo)" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Failed: $_" -ForegroundColor Red
}

# 2. Calculator
Write-Host "`n2. Testing Calculator..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BaseUrl/api/agent/calculator-service/calculate" `
        -Method POST -ContentType "application/json" `
        -Body '{"params": {"expression": "42 * 2"}}'
    Write-Host "   ✓ Result: $($response.result.result)" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Failed: $_" -ForegroundColor Red
}

# 3. Weather
Write-Host "`n3. Testing Weather..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BaseUrl/api/agent/weather-service/current-weather" `
        -Method POST -ContentType "application/json" `
        -Body '{"params": {"city": "Milan"}}'
    Write-Host "   ✓ Weather: $($response.result.temperature)°C, $($response.result.description)" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Failed: $_" -ForegroundColor Red
}

# 4. Search Restaurants
Write-Host "`n4. Testing Restaurant Search..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BaseUrl/api/agent/booking-service/search-restaurants" `
        -Method POST -ContentType "application/json" `
        -Body '{"params": {"cuisine": "Italian"}}'
    Write-Host "   ✓ Found $($response.result.count) restaurants" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Failed: $_" -ForegroundColor Red
}

# 5. Check Stats
Write-Host "`n5. Checking Stats..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BaseUrl/api/stats" -Method GET
    Write-Host "   ✓ Total Requests: $($response.stats.total_requests)" -ForegroundColor Green
    Write-Host "   ✓ Total Bookings: $($response.stats.total_bookings)" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Failed: $_" -ForegroundColor Red
}

Write-Host "`n=== All Tests Complete ===" -ForegroundColor Green
Write-Host "Dashboard: $BaseUrl/demo" -ForegroundColor Cyan