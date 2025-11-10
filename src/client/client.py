"""
WAW PoC Client
Implements agent-side discovery and service invocation following WAW protocols.
"""

import requests
import json
from typing import Dict, List, Optional, Any
from jsonschema import validate, ValidationError
import os


class WAWClient:
    """
    World Agent Web Client
    Handles discovery, validation, and invocation of WAW-enabled services.
    """
    
    def __init__(self, schema_path: Optional[str] = None):
        """
        Initialize WAW client.
        
        Args:
            schema_path: Path to manifest JSON schema for validation
        """
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'WAW-Client/1.0',
            'Accept': 'application/json'
        })
        self._last_base_url = None  # ← AGGIUNGI QUESTA RIGA

        
        # Load schema if provided
        self.schema = None
        if schema_path and os.path.exists(schema_path):
            with open(schema_path, 'r') as f:
                self.schema = json.load(f)
        
        # Cache for discovered manifests
        self.manifest_cache = {}
    
    # === DISCOVERY LAYER ===
    
    def discover_manifest(self, base_url: str, validate_schema: bool = True) -> Optional[Dict]:
        """
        Discover and retrieve agent manifest from a URL.
        Implements Algorithm: DISCOVER_MANIFEST(url) from spec.
        
        Args:
            base_url: Base URL of the service (e.g., 'http://localhost:5000')
            validate_schema: Whether to validate against JSON schema
            
        Returns:
            Manifest dictionary if found and valid, None otherwise
        """
        # Check cache first
        if base_url in self.manifest_cache:
            print(f"📋 Using cached manifest for {base_url}")
            return self.manifest_cache[base_url]
        
        # Try standard locations
        attempts = [
            f"{base_url}/agent-manifest.json",
            f"{base_url}/.well-known/agent-manifest.json"
        ]
        
        for attempt_url in attempts:
            try:
                print(f"🔍 Attempting discovery at: {attempt_url}")
                response = self.session.get(attempt_url, timeout=5)
                
                if response.status_code == 200:
                    manifest = response.json()
                    
                    # Validate schema if requested and schema available
                    if validate_schema and self.schema:
                        try:
                            validate(instance=manifest, schema=self.schema)
                            print(f"✅ Manifest schema validation passed")
                        except ValidationError as e:
                            print(f"❌ Schema validation failed: {e.message}")
                            continue
                    
                    # Cache the manifest
                    self.manifest_cache[base_url] = manifest
                    self._last_base_url = base_url  # ← AGGIUNGI QUESTA RIGA
                    print(f"✅ Manifest discovered successfully")
                    return manifest
                    
            except requests.RequestException as e:
                print(f"⚠️  Request failed: {e}")
                continue
            except json.JSONDecodeError:
                print(f"⚠️  Invalid JSON response")
                continue
        
        print(f"❌ No manifest found at {base_url}")
        return None
    
    def list_agents(self, manifest: Dict) -> List[Dict]:
        """
        Extract list of available agents from manifest.
        
        Args:
            manifest: The discovered manifest
            
        Returns:
            List of agent definitions
        """
        return manifest.get('agents', [])
    
    def find_agent_by_id(self, manifest: Dict, agent_id: str) -> Optional[Dict]:
        """
        Find a specific agent by ID.
        
        Args:
            manifest: The discovered manifest
            agent_id: ID of the agent to find
            
        Returns:
            Agent definition if found, None otherwise
        """
        agents = self.list_agents(manifest)
        for agent in agents:
            if agent.get('id') == agent_id:
                return agent
        return None
    
    def list_capabilities(self, agent: Dict) -> List[Dict]:
        """
        Get list of capabilities for an agent.
        
        Args:
            agent: Agent definition
            
        Returns:
            List of capability definitions
        """
        return agent.get('capabilities', [])
    
    # === INVOCATION LAYER ===
    
    def invoke_capability(
        self,
        agent: Dict,
        capability_id: str,
        params: Dict[str, Any],
        validate_input: bool = True,
        validate_output: bool = True
    ) -> Dict:
        """
        Invoke a specific capability of an agent.
        Implements Algorithm: INVOKE_SERVICE(agent, capability, params) from spec.
        
        Args:
            agent: Agent definition from manifest
            capability_id: ID of the capability to invoke
            params: Parameters for the capability
            validate_input: Whether to validate input against schema
            validate_output: Whether to validate output against schema
            
        Returns:
            Response dictionary with 'result' or 'error'
        """
        # Find the capability
        capability = None
        for cap in agent.get('capabilities', []):
            if cap.get('id') == capability_id:
                capability = cap
                break
        
        if not capability:
            return {
                'error': {
                    'code': 'CAPABILITY_NOT_FOUND',
                    'message': f'Capability "{capability_id}" not found in agent "{agent.get("id")}"'
                }
            }
        
        # Validate input parameters
        if validate_input and 'input_schema' in capability:
            try:
                validate(instance=params, schema=capability['input_schema'])
                print(f"✅ Input validation passed")
            except ValidationError as e:
                return {
                    'error': {
                        'code': 'INVALID_PARAMETERS',
                        'message': f'Input validation failed: {e.message}'
                    }
                }
        
        # Build endpoint URL (handle both absolute and relative URLs)
        agent_endpoint = agent['endpoint']

        if agent_endpoint.startswith('http://') or agent_endpoint.startswith('https://'):
            # Absolute URL - use as is
            endpoint = f"{agent_endpoint}/{capability_id}"
        else:
            # Relative URL - use cached base URL
            if not self._last_base_url:
                return {
                    'error': {
                        'code': 'NO_BASE_URL',
                        'message': 'No base URL available for relative endpoint resolution'
                    }
                }
            
            base_url = self._last_base_url.rstrip('/')
            agent_endpoint = agent_endpoint.lstrip('/')
            endpoint = f"{base_url}/{agent_endpoint}/{capability_id}"

        print(f"📤 Invoking: {endpoint}")
        request_body = {
            'params': params
        }
        
        headers = {
            'Content-Type': 'application/json',
            'X-WAW-Version': '1.0',
            'X-WAW-Agent-Id': agent['id'],
            'X-WAW-Capability-Id': capability_id
        }
        
        print(f"📤 Invoking: {endpoint}")
        print(f"   Params: {json.dumps(params, indent=2)}")
        
        # Execute request
        try:
            response = self.session.post(
                endpoint,
                json=request_body,
                headers=headers,
                timeout=10
            )
            
            response_data = response.json()
            
            # Check for HTTP errors
            if response.status_code >= 400:
                print(f"❌ Request failed with status {response.status_code}")
                return response_data
            
            # Validate output
            if validate_output and 'result' in response_data and 'output_schema' in capability:
                try:
                    validate(instance=response_data['result'], schema=capability['output_schema'])
                    print(f"✅ Output validation passed")
                except ValidationError as e:
                    return {
                        'error': {
                            'code': 'INVALID_RESPONSE',
                            'message': f'Output validation failed: {e.message}'
                        }
                    }
            
            print(f"✅ Request successful")
            return response_data
            
        except requests.RequestException as e:
            return {
                'error': {
                    'code': 'REQUEST_FAILED',
                    'message': f'Failed to invoke service: {str(e)}'
                }
            }
        except json.JSONDecodeError:
            return {
                'error': {
                    'code': 'INVALID_RESPONSE',
                    'message': 'Response is not valid JSON'
                }
            }
    
    # === UTILITY METHODS ===
    
    def print_manifest_summary(self, manifest: Dict):
        """Pretty print a summary of the manifest."""
        print("\n" + "=" * 60)
        print("MANIFEST SUMMARY")
        print("=" * 60)
        
        metadata = manifest.get('metadata', {})
        print(f"Service: {metadata.get('name', 'Unknown')}")
        print(f"Description: {metadata.get('description', 'N/A')}")
        print(f"Version: {manifest.get('version', 'Unknown')}")
        
        agents = manifest.get('agents', [])
        print(f"\nAvailable Agents: {len(agents)}")
        
        for agent in agents:
            print(f"\n  🤖 {agent.get('name')} (id: {agent.get('id')})")
            print(f"     Type: {agent.get('type')}")
            print(f"     Description: {agent.get('description')}")
            print(f"     Pricing: {agent.get('pricing', {}).get('type', 'unknown')}")
            
            capabilities = agent.get('capabilities', [])
            print(f"     Capabilities: {len(capabilities)}")
            for cap in capabilities:
                print(f"       • {cap.get('id')}: {cap.get('description')}")
        
        print("=" * 60 + "\n")
    
    def print_response(self, response: Dict):
        """Pretty print a service response."""
        print("\n" + "-" * 60)
        if 'error' in response:
            print("❌ ERROR")
            print(f"   Code: {response['error'].get('code')}")
            print(f"   Message: {response['error'].get('message')}")
        elif 'result' in response:
            print("✅ SUCCESS")
            print(f"   Result: {json.dumps(response['result'], indent=2)}")
            if 'metadata' in response:
                print(f"   Metadata: {json.dumps(response['metadata'], indent=2)}")
        else:
            print("⚠️  UNEXPECTED RESPONSE FORMAT")
            print(json.dumps(response, indent=2))
        print("-" * 60 + "\n")


def main():
    """Example usage of WAW client."""
    print("\n" + "=" * 60)
    print("WAW CLIENT - PROOF OF CONCEPT")
    print("=" * 60 + "\n")
    
    # Initialize client
    schema_path = os.path.join(
        os.path.dirname(__file__),
        '../schemas/manifest-schema.json'
    )
    client = WAWClient(schema_path=schema_path)
    
    # Service URL
    base_url = "http://localhost:5000"
    
    # Step 1: Discover manifest
    print("STEP 1: DISCOVERY")
    print("-" * 60)
    manifest = client.discover_manifest(base_url)
    
    if not manifest:
        print("❌ Failed to discover manifest. Is the server running?")
        return
    
    # Print manifest summary
    client.print_manifest_summary(manifest)
    
    # Step 2: Invoke echo service
    print("\nSTEP 2: INVOKE ECHO SERVICE")
    print("-" * 60)
    echo_agent = client.find_agent_by_id(manifest, 'echo-service')
    if echo_agent:
        response = client.invoke_capability(
            agent=echo_agent,
            capability_id='echo',
            params={'message': 'Hello, World Agent Web!'}
        )
        client.print_response(response)
    
    # Step 3: Invoke calculator
    print("\nSTEP 3: INVOKE CALCULATOR SERVICE")
    print("-" * 60)
    calc_agent = client.find_agent_by_id(manifest, 'calculator-service')
    if calc_agent:
        # Test calculation
        response = client.invoke_capability(
            agent=calc_agent,
            capability_id='calculate',
            params={'expression': '(10 + 5) * 2'}
        )
        client.print_response(response)
        
        # Test statistics
        print("\nSTEP 4: INVOKE STATISTICS SERVICE")
        print("-" * 60)
        response = client.invoke_capability(
            agent=calc_agent,
            capability_id='statistics',
            params={'numbers': [1, 2, 3, 4, 5, 10, 15, 20]}
        )
        client.print_response(response)
    
    # Step 5: Test error handling
    print("\nSTEP 5: TEST ERROR HANDLING")
    print("-" * 60)
    if calc_agent:
        # Invalid expression
        response = client.invoke_capability(
            agent=calc_agent,
            capability_id='calculate',
            params={'expression': '10 / 0'}
        )
        client.print_response(response)
    
    print("\n" + "=" * 60)
    print("PoC COMPLETE!")
    print("=" * 60 + "\n")


if __name__ == '__main__':
    main()
