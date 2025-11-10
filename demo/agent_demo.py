"""
WAW Agent Demo - Autonomous AI Agent
Uses Claude API with function calling to discover and use WAW services
"""

import os
import sys
import json
from typing import Dict, List, Any, Optional
from anthropic import Anthropic
from colorama import Fore, Style, init
init(autoreset=True)

# Add parent directory to path to import WAW client
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from client.client import WAWClient


class WAWAgent:
    """
    Autonomous agent that discovers and uses WAW services via Claude API
    """
    
    def __init__(self, api_key: str, waw_server_url: str):
        """
        Initialize agent with Anthropic API key and WAW server URL
        
        Args:
            api_key: Anthropic API key
            waw_server_url: Base URL of WAW server
        """
        self.anthropic = Anthropic(api_key=api_key)
        self.waw_client = WAWClient()
        self.server_url = waw_server_url
        self.discovered_manifest = None
        
        print(f"🤖 WAW Agent initialized")
        print(f"📡 Server: {waw_server_url}\n")
    
    def _get_tools(self) -> List[Dict]:
        """
        Define tools (functions) available to Claude
        These are the WAW operations
        """
        return [
            {
                "name": "discover_waw_services",
                "description": "Discover available WAW services by fetching the agent manifest from a URL. This reveals what services are available and their capabilities. Call this first before using any services.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "Base URL of the WAW service (e.g., https://example.com)"
                        }
                    },
                    "required": ["url"]
                }
            },
            {
                "name": "invoke_waw_capability",
                "description": "Invoke a specific capability of a discovered WAW service. Use this after discovering services to actually call them. The agent_id and capability_id must match what was discovered in the manifest.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "agent_id": {
                            "type": "string",
                            "description": "ID of the agent/service (e.g., 'weather-service', 'booking-service')"
                        },
                        "capability_id": {
                            "type": "string",
                            "description": "ID of the capability to invoke (e.g., 'current-weather', 'search-restaurants')"
                        },
                        "params": {
                            "type": "object",
                            "description": "Parameters for the capability, must match the input schema from the manifest"
                        }
                    },
                    "required": ["agent_id", "capability_id", "params"]
                }
            }
        ]
    
    def _execute_tool(self, tool_name: str, tool_input: Dict) -> Dict:
        """
        Execute a tool call from Claude
        
        Args:
            tool_name: Name of the tool to execute
            tool_input: Input parameters for the tool
            
        Returns:
            Result of the tool execution
        """
        print(f"{Fore.CYAN}🔧 Executing tool: {tool_name}")
        print(f"   Input: {json.dumps(tool_input, indent=2)}")
        
        if tool_name == "discover_waw_services":
            # Discover services
            url = tool_input["url"]
            manifest = self.waw_client.discover_manifest(url, validate_schema=False)
            
            if manifest:
                self.discovered_manifest = manifest
                
                # Return simplified version for Claude
                result = {
                    "success": True,
                    "service_name": manifest.get("metadata", {}).get("name", "Unknown"),
                    "agents": []
                }
                
                for agent in manifest.get("agents", []):
                    result["agents"].append({
                        "id": agent["id"],
                        "name": agent["name"],
                        "type": agent["type"],
                        "description": agent["description"],
                        "capabilities": [
                            {
                                "id": cap["id"],
                                "description": cap["description"]
                            }
                            for cap in agent.get("capabilities", [])
                        ]
                    })
                
                print(f"{Fore.GREEN}✅ Discovered: {result['service_name']}")
                print(f"   Found {len(result['agents'])} agents")
                return result
            else:
                print("❌ Discovery failed")
                return {
                    "success": False,
                    "error": "Failed to discover manifest"
                }
        
        elif tool_name == "invoke_waw_capability":
            # Invoke capability
            if not self.discovered_manifest:
                return {
                    "success": False,
                    "error": "No manifest discovered yet. Call discover_waw_services first."
                }
            
            agent_id = tool_input["agent_id"]
            capability_id = tool_input["capability_id"]
            params = tool_input["params"]
            
            # Find agent in manifest
            agent = self.waw_client.find_agent_by_id(
                self.discovered_manifest, 
                agent_id
            )
            
            if not agent:
                return {
                    "success": False,
                    "error": f"Agent '{agent_id}' not found in manifest"
                }
            
            # Invoke capability
            response = self.waw_client.invoke_capability(
                agent=agent,
                capability_id=capability_id,
                params=params,
                validate_input=True,
                validate_output=True
            )
            
            if "error" in response:
                print(f"❌ Invocation failed: {response['error']['message']}")
                return {
                    "success": False,
                    "error": response["error"]["message"]
                }
            else:
                print(f"✅ Invocation successful")
                return {
                    "success": True,
                    "result": response.get("result", {})
                }
        
        else:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}"
            }
    
    def run(self, user_request: str, max_turns: int = 20) -> str:
        """
        Run the agent with a user request
        
        Args:
            user_request: What the user wants the agent to do
            max_turns: Maximum number of conversation turns
            
        Returns:
            Final response from Claude
        """
        print("=" * 70)
        print("🚀 AGENT STARTED")
        print("=" * 70)
        print(f"\n📝 User Request:\n{user_request}\n")
        print("-" * 70)
        
        # Add system instructions to guide Claude
        system_prompt = f"""You are an autonomous AI agent that can discover and use web services through the WAW (World Agent Web) protocols.

    You have access to a WAW service at: {self.server_url}

    IMPORTANT INSTRUCTIONS:
    1. ALWAYS start by calling the 'discover_waw_services' tool with the URL: {self.server_url}
    2. After discovering services, examine the available agents and their capabilities
    3. Use the 'invoke_waw_capability' tool to call specific services
    4. Chain multiple service calls together to accomplish complex tasks
    5. Provide a clear, detailed summary of what you accomplished

    Available tools:
    - discover_waw_services: Discovers what services are available at a URL
    - invoke_waw_capability: Calls a specific service capability

    Do NOT ask the user for the service URL - it's already provided above. Start by discovering services immediately."""
        
        messages = [
            {
                "role": "user",
                "content": user_request
            }
        ]
        
        for turn in range(max_turns):
            print(f"\n🔄 Turn {turn + 1}")
            print("-" * 70)
            
            # Call Claude
            response = self.anthropic.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                system=system_prompt,
                tools=self._get_tools(),
                messages=messages
            )
            
            print(f"{Fore.YELLOW}💭 Claude's thinking...")
            
            # Check if Claude wants to use tools
            if response.stop_reason == "tool_use":
                # Claude wants to use tools
                tool_results = []
                
                for block in response.content:
                    if block.type == "text":
                        print(f"   {block.text}")
                    elif block.type == "tool_use":
                        # Execute the tool
                        result = self._execute_tool(
                            block.name,
                            block.input
                        )
                        
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result)
                        })
                
                # Add assistant's response to conversation
                messages.append({
                    "role": "assistant",
                    "content": response.content
                })
                
                # Add tool results
                messages.append({
                    "role": "user",
                    "content": tool_results
                })
                
            elif response.stop_reason == "end_turn":
                # Claude is done, has final answer
                final_text = ""
                for block in response.content:
                    if block.type == "text":
                        final_text += block.text
                
                print("\n" + "=" * 70)
                print("✅ AGENT COMPLETED")
                print("=" * 70)
                return final_text
            
            else:
                # Unexpected stop reason
                print(f"⚠️ Unexpected stop reason: {response.stop_reason}")
                break
        
        print("\n⚠️ Max turns reached")
        return "Agent reached maximum conversation turns without completing the task."


def main():
    """
    Example usage of WAW Agent
    """
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    
    api_key = os.getenv("ANTHROPIC_API_KEY")
    server_url = os.getenv("WAW_SERVER_URL")
    
    if not api_key:
        print("❌ Error: ANTHROPIC_API_KEY not set in .env file")
        return
    
    if not server_url:
        print("❌ Error: WAW_SERVER_URL not set in .env file")
        return
    
    # Create agent
    agent = WAWAgent(api_key=api_key, waw_server_url=server_url)
    
    # Example request
    user_request = """
    I want to have dinner in Milan tomorrow at 8pm.
    Please:
    1. Check the weather forecast for Milan tomorrow
    2. Find a good Italian restaurant
    3. Check if they have availability for 2 people at 8pm
    4. Make a reservation
    
    My name is Marco Rossi and my phone is +39 333 1234567.
    """
    
    # Run agent
    result = agent.run(user_request)
    
    # Print final result
    print("\n" + "=" * 70)
    print("📋 FINAL RESULT")
    print("=" * 70)
    print(result)
    print("=" * 70)


if __name__ == "__main__":
    main()