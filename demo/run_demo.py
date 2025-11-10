"""
WAW Demo Runner - Interactive demo of the autonomous agent
"""

import os
import sys
from dotenv import load_dotenv
from agent_demo import WAWAgent


def print_header():
    """Print demo header"""
    print("\n" + "=" * 70)
    print("🌍 WAW - AUTONOMOUS AGENT DEMO")
    print("=" * 70)
    print("\nThis demo shows an AI agent discovering and using web services")
    print("through the WAW (World Agent Web) protocols.\n")
    print("The agent will:")
    print("  • Discover available services automatically")
    print("  • Check weather conditions")
    print("  • Search for restaurants")
    print("  • Make a dinner reservation")
    print("\nAll without any hardcoded integrations! 🚀\n")
    print("=" * 70 + "\n")


def run_dinner_scenario():
    """Run the dinner planning scenario"""
    # Load environment
    load_dotenv()
    
    api_key = os.getenv("ANTHROPIC_API_KEY")
    server_url = os.getenv("WAW_SERVER_URL")
    
    if not api_key or not server_url:
        print("❌ Error: Missing configuration in .env file")
        print("\nPlease create a .env file with:")
        print("  ANTHROPIC_API_KEY=your-key-here")
        print("  WAW_SERVER_URL=https://web-production-73c2.up.railway.app")
        return
    
    # Create agent
    agent = WAWAgent(api_key=api_key, waw_server_url=server_url)
    
    # Scenario: Dinner in Milan
    scenario = """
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
    
    Please give me a complete summary of the plan when done!
    """
    
    # Run agent
    result = agent.run(scenario)
    
    # Print result
    print("\n" + "=" * 70)
    print("📋 AGENT'S FINAL PLAN")
    print("=" * 70)
    print("\n" + result + "\n")
    print("=" * 70)
    print("\n✅ Demo completed!")
    print(f"\n📊 View live stats: {server_url}/demo")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    print_header()
    
    input("Press Enter to start the demo...")
    print()
    
    try:
        run_dinner_scenario()
    except KeyboardInterrupt:
        print("\n\n⚠️ Demo interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()