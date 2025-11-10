# WAW Agent Demo - Example Output

This shows a complete autonomous workflow where Claude discovers and uses WAW services.

## Scenario

**User Request:**
> "Plan dinner in Milan tomorrow at 8pm for 2 people. Check weather, find Italian restaurant, make reservation."

**Agent Details:**
- Name: Marco Rossi
- Phone: +39 333 1234567

---

## Complete Terminal Output
```
🤖 WAW Agent initialized
📡 Server: https://web-production-73c2.up.railway.app

======================================================================
🚀 AGENT STARTED
======================================================================

📝 User Request:
    I want to plan dinner in Milan tomorrow evening.
    
    Please help me:
    1. Check what the weather will be like tomorrow in Milan
    2. Find Italian restaurants in Milan
    3. Check if there's availability for dinner at 8pm for 2 people
    4. Make a reservation
    
    My details:
    - Name: Marco Rossi
    - Phone: +39 333 1234567
    - Party size: 2 people
    - Date: Tomorrow (2025-11-06)
    - Time: 20:00 (8pm)

----------------------------------------------------------------------

🔄 Turn 1
----------------------------------------------------------------------
💭 Claude's thinking...
   I'll help you plan your dinner in Milan! Let me start by discovering what 
   services are available and then work through your requests step by step.
   
🔧 Executing tool: discover_waw_services
   Input: {
     "url": "https://web-production-73c2.up.railway.app"
   }
🔍 Attempting discovery at: https://web-production-73c2.up.railway.app/agent-manifest.json
✅ Manifest discovered successfully
✅ Discovered: WAW PoC Service
   Found 4 agents

🔄 Turn 2
----------------------------------------------------------------------
💭 Claude's thinking...
   Perfect! I found the services we need. I can see there's a weather service 
   and a restaurant booking service available. Let me work through your requests:
   
   ## 1. First, let me check the weather forecast for Milan tomorrow:
   
🔧 Executing tool: invoke_waw_capability
   Input: {
     "agent_id": "weather-service",
     "capability_id": "forecast",
     "params": {
       "city": "Milan",
       "days": 2
     }
   }
✅ Input validation passed
📤 Invoking: https://web-production-73c2.up.railway.app/api/agent/weather-service/forecast
   Params: {
     "city": "Milan",
     "days": 2
   }
✅ Output validation passed
✅ Request successful
✅ Invocation successful

🔄 Turn 3
----------------------------------------------------------------------
💭 Claude's thinking...
   ## 2. Now let me search for Italian restaurants in Milan:
   
🔧 Executing tool: invoke_waw_capability
   Input: {
     "agent_id": "booking-service",
     "capability_id": "search-restaurants",
     "params": {}
   }
✅ Input validation passed
📤 Invoking: https://web-production-73c2.up.railway.app/api/agent/booking-service/search-restaurants
   Params: {}
✅ Output validation passed
✅ Request successful
✅ Invocation successful

🔄 Turn 4
----------------------------------------------------------------------
💭 Claude's thinking...
   Great! I found "La Bella Vita" which serves Italian cuisine. Let me check 
   availability at La Bella Vita for tomorrow at 8pm for 2 people:
   
🔧 Executing tool: invoke_waw_capability
   Input: {
     "agent_id": "booking-service",
     "capability_id": "check-availability",
     "params": {
       "restaurant_name": "La Bella Vita",
       "date": "2025-11-06",
       "time": "20:00",
       "party_size": 2
     }
   }
✅ Input validation passed
📤 Invoking: https://web-production-73c2.up.railway.app/api/agent/booking-service/check-availability
   Params: {
     "restaurant_name": "La Bella Vita",
     "date": "2025-11-06",
     "time": "20:00",
     "party_size": 2
   }
✅ Output validation passed
✅ Request successful
✅ Invocation successful

🔄 Turn 5
----------------------------------------------------------------------
💭 Claude's thinking...
   Excellent! La Bella Vita has availability tomorrow at 8pm for 2 people.
   
   ## 4. Now let me make the reservation with your details:
   
🔧 Executing tool: invoke_waw_capability
   Input: {
     "agent_id": "booking-service",
     "capability_id": "create-booking",
     "params": {
       "restaurant_name": "La Bella Vita",
       "date": "2025-11-06",
       "time": "20:00",
       "party_size": 2,
       "customer_name": "Marco Rossi",
       "customer_phone": "+39 333 1234567"
     }
   }
✅ Input validation passed
📤 Invoking: https://web-production-73c2.up.railway.app/api/agent/booking-service/create-booking
   Params: {
     "restaurant_name": "La Bella Vita",
     "date": "2025-11-06",
     "time": "20:00",
     "party_size": 2,
     "customer_name": "Marco Rossi",
     "customer_phone": "+39 333 1234567"
   }
✅ Output validation passed
✅ Request successful
✅ Invocation successful

🔄 Turn 6
----------------------------------------------------------------------
💭 Claude's thinking...

======================================================================
✅ AGENT COMPLETED
======================================================================

======================================================================
📋 AGENT'S FINAL PLAN
======================================================================

Perfect! Your reservation has been successfully created!

# 🍽️ Complete Dinner Plan Summary for Milan - Tomorrow Evening (November 6, 2025)

## ☀️ Weather Forecast
- **Conditions**: Partly cloudy
- **Temperature**: High 20.0°C, Low 18.0°C
- **Precipitation chance**: 30%
- Perfect weather for an evening out!

## 🍕 Restaurant Selection
- **Restaurant**: La Bella Vita
- **Location**: Downtown (Milan area)
- **Cuisine**: Italian (exactly what you wanted!)
- **Capacity**: 50 guests, 17 tables available

## ✅ Reservation Confirmed
- **Booking ID**: AC0B02AF
- **Date**: November 6, 2025 (Tomorrow)
- **Time**: 8:00 PM (20:00)
- **Party size**: 2 people
- **Customer**: Marco Rossi
- **Phone**: +39 333 1234567
- **Table**: #1 (Indoor seating)
- **Status**: CONFIRMED

## 📋 Summary
Your dinner plan is all set! You'll have lovely weather (partly cloudy, around 20°C) 
for your evening out in Milan tomorrow. I've secured you a table at La Bella Vita, 
an Italian restaurant in downtown Milan, for 8pm tomorrow for 2 people. Your reservation 
is confirmed with booking ID AC0B02AF, and you're assigned to table #1 with indoor seating.

Enjoy your Italian dinner tomorrow evening! 🇮🇹

======================================================================

✅ Demo completed!

📊 View live stats: https://web-production-73c2.up.railway.app/demo
======================================================================
```

---

## What Happened

**Autonomous Workflow (6 turns):**
1. **Discovery** - Agent found 4 services (weather, booking, calculator, echo)
2. **Weather** - Checked Milan forecast (20°C, partly cloudy)
3. **Search** - Found Italian restaurants
4. **Availability** - Confirmed La Bella Vita has tables
5. **Booking** - Created reservation (ID: AC0B02AF)
6. **Summary** - Composed final plan

**Key Points:**
- No hardcoded integrations
- Agent decided workflow autonomously
- Type-safe validation at each step
- Real state change (booking created)
- Complete in ~30 seconds

---

## Try It Yourself
```bash
cd demo
pip install -r requirements.txt
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
python run_demo.py
```

**Dashboard:** https://web-production-73c2.up.railway.app/demo