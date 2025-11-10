# WAW vs Alternatives

This document compares the World Agent Web (WAW) with existing approaches to agent-service integration.

## TL;DR

| Approach | Discovery | Data Format | Best For |
|----------|-----------|-------------|----------|
| **Web Search (Today)** | Google/Bing | HTML scraping | Human browsing |
| **WAW** | Manifest | JSON Schema | Agent-to-service |
| **MCP** | Config file | Tool definition | Desktop integration |
| **Function Calling** | Client-defined | JSON | Tight coupling |

---

## WAW vs Current Web Access (The Status Quo)

### How Agents Access Web Today

Currently, LLMs like Claude and ChatGPT use:

**1. Web Search Tool**
- Uses search engines (Brave, Google)
- Returns text snippets + URLs
- Generic, not service-specific

**2. Web Fetch Tool**  
- Downloads HTML from URLs
- Parses unstructured content
- Hopes format hasn't changed

**Example flow:**
```
User: "What's the weather in Milan?"
  ↓
Agent: web_search("milan weather today")
  ↓
Returns: List of weather sites
  ↓
Agent: web_fetch("https://weather.com/milan")
  ↓
Returns: <html><div class="temp">18°C</div>...</html>
  ↓
Agent: Parse HTML, extract "18°C" (hope structure is correct)
```

### Problems with Current Approach

| Problem | Impact |
|---------|--------|
| **No standardization** | Every site different |
| **Fragile scraping** | Breaks when HTML changes |
| **No auto-discovery** | Agent must know which sites exist |
| **No schema** | Can't validate data |
| **No declared capabilities** | Agent guesses what site can do |
| **Slow** | Search → Fetch → Parse → Hope |

### How WAW Solves This

**Same scenario with WAW:**
```
User: "What's the weather in Milan?"
  ↓
Agent: discover("https://weather.example.com")
  ↓
Returns: Manifest with "current-weather" capability
  ↓
Agent: invoke(weather, "current-weather", {city: "Milan"})
  ↓
Returns: {"temperature": 18, "units": "celsius"} (validated!)
```

### Comparison Table

| Aspect | Web Search/Fetch | WAW |
|--------|------------------|-----|
| **Discovery** | Generic search | Standardized manifest |
| **Data Format** | Unstructured HTML | JSON Schema validated |
| **Reliability** | Breaks on site changes | Contract guaranteed |
| **Speed** | Search→Fetch→Parse | Direct invocation |
| **Type Safety** | None | Schema validation |
| **Self-documentation** | Manual docs | Manifest |

### Key Insight

**Web Search is for humans. WAW is for agents.**

Just as APIs are better than web scraping for programmatic access,
WAW is better than web search for agent access.

---

## Model Context Protocol (MCP)

### What is MCP?

Model Context Protocol (by Anthropic) enables AI applications to connect with local data sources and tools.

**Primary Use Case**: Desktop application integration
- Connect Claude Desktop to local files, databases, APIs
- Access private company data
- Integrate with desktop tools (IDEs, terminals)

### MCP vs WAW

| Aspect | MCP | WAW |
|--------|-----|-----|
| **Scope** | Local/private tools | Web services |
| **Transport** | stdio, SSE | HTTP/HTTPS |
| **Discovery** | Config file | HTTP endpoints |
| **Security** | Local trust | Internet security |
| **Use Case** | Desktop integration | Service marketplace |

### When to Use Each

**Use MCP when:**
- Integrating with local desktop applications
- Accessing private company data/APIs
- Building IDE or terminal integrations
- Users need direct file system access

**Use WAW when:**
- Building public web services for agents
- Creating service marketplaces
- Enabling service discovery across the internet
- Services need HTTP-based access

### Can They Work Together?

**Yes!** Example architecture:

```
┌──────────────┐     MCP      ┌─────────────┐
│ Claude       │─────────────>│ Local Tool  │
│ Desktop      │              │ (MCP Server)│
└──────────────┘              └─────────────┘
       │                             │
       │                             │ uses
       │                             ▼
       │     WAW              ┌─────────────┐
       └─────────────────────>│ Web Service │
                              │ (WAW Server)│
                              └─────────────┘
```

**Pattern**: MCP tool wraps WAW service
- MCP server discovers WAW services
- Exposes them as MCP tools
- Claude uses MCP protocol locally
- MCP server calls WAW services remotely

---

## Agent-to-Agent (A2A) Protocol

### What is A2A?

A2A (Agent-to-Agent) is a protocol for **direct communication between autonomous AI agents**, 
not between agents and web services.

**Key difference:**
- **A2A:** Agent ↔ Agent (peer-to-peer collaboration)
- **WAW:** Agent → Web Service (client-server invocation)

### How A2A Works
```
Agent Orchestrator: "I need to book restaurant + taxi"
         ↓
Delegates to Agent Booking (specialized)
         ↓
Agent Booking: executes both bookings
         ↓
Returns results to Orchestrator
```

### A2A vs WAW

| Aspect | A2A | WAW |
|--------|-----|-----|
| **Communication** | Agent ↔ Agent | Agent → Service |
| **Autonomy** | Both autonomous | Service is passive |
| **Purpose** | Collaboration/delegation | Invoke capabilities |
| **Discovery** | Find other agents | Find web services |
| **Example** | Trading agent delegates to research agent | Weather agent calls weather API |

### Use Case Comparison

#### A2A Scenario: Multi-agent collaboration
```
Travel Planning Agent (coordinator)
  ↓ delegates to
  ├─→ Flight Booking Agent (specialist)
  ├─→ Hotel Booking Agent (specialist)
  └─→ Restaurant Agent (specialist)
  
Each agent makes autonomous decisions
Agents negotiate and coordinate
```

#### WAW Scenario: Service invocation
```
Travel Agent (single)
  ↓ invokes
  ├─→ Flight API (WAW service)
  ├─→ Hotel API (WAW service)
  └─→ Restaurant API (WAW service)
  
Agent orchestrates directly
Services respond to requests
```

### Complementary, Not Competitive

A2A and WAW solve different problems and can work together:
```
Agent Coordinator (A2A orchestration layer)
         ↓
    ├─→ Agent 1 (A2A) ──→ Weather Service (WAW)
    ├─→ Agent 2 (A2A) ──→ Booking Service (WAW)
    └─→ Agent 3 (A2A) ──→ Payment Service (WAW)
```

**Use A2A when:**
- Complex multi-agent orchestration needed
- Agents need to negotiate/collaborate
- Task delegation between autonomous agents

**Use WAW when:**
- Accessing web APIs/services
- Need type-safe service invocation
- Service discovery and standardized communication

### Current Status

- **A2A:** Proposed by Google and others, in standardization phase
- **WAW:** Focus on agent-to-web communication, HTTP-native
- **Relationship:** Complementary layers in the agent ecosystem

**Analogy:**
- A2A = Distributed agents (like microservices talking to each other)
- WAW = Client-server (like HTTP API calls)

Both are needed for a complete agent infrastructure.

---

## Function Calling (OpenAI/Claude)

### What is Function Calling?

LLM providers allow models to call predefined functions during generation.

**How it works**:
1. Client defines functions with schemas
2. Model decides when to call functions
3. Client executes functions
4. Results returned to model

### Function Calling vs WAW

| Aspect | Function Calling | WAW |
|--------|-----------------|-----|
| **Definition** | Client-side | Server-side |
| **Discovery** | Hardcoded | Dynamic |
| **Schema Location** | API request | Manifest file |
| **Suitable For** | App-specific | Service ecosystem |

### Relationship

**WAW complements function calling**:

```python
# Without WAW: Hardcoded function definitions
functions = [
    {
        "name": "get_weather",
        "parameters": {...}  # Manually defined
    }
]

# With WAW: Dynamic discovery
manifest = discover_waw_service("https://weather.example.com")
functions = convert_waw_to_functions(manifest)  # Auto-generated
```

**Benefits**:
- No manual schema maintenance
- Services self-describe
- Easy to add new services
- Clients discover capabilities dynamically

---

## Custom REST APIs

### The Current Approach

Most services today use custom REST APIs:
- Each service has unique structure
- Documentation varies widely
- No standard discovery mechanism
- Agents need custom integration code

### Custom APIs vs WAW

| Aspect | Custom APIs | WAW |
|--------|-------------|-----|
| **Discovery** | Manual docs | Automatic manifest |
| **Schema** | Often informal | JSON Schema required |
| **Errors** | Varied formats | Standardized |
| **Agent Integration** | Custom code | Generic client |

### Migration Path

Services can adopt WAW incrementally:

```
Phase 1: Add WAW manifest alongside existing API
Phase 2: Implement WAW-compliant endpoints  
Phase 3: Agents use WAW discovery
Phase 4: Deprecate custom documentation (optional)
```

**Key Point**: WAW doesn't replace REST—it standardizes it.

---

## GraphQL

### GraphQL vs WAW

| Aspect | GraphQL | WAW |
|--------|---------|-----|
| **Query Language** | Rich, flexible | Simple POST |
| **Schema** | GraphQL SDL | JSON Schema |
| **Discovery** | Introspection | Manifest |
| **Complexity** | Higher | Lower |

### When to Use Each

**GraphQL**: Complex data requirements, flexible querying  
**WAW**: Simple service invocation, agent-friendly discovery

**Could combine**: WAQL (GraphQL service exposed via WAW manifest)

---

## OpenAPI/Swagger

### OpenAPI vs WAW

| Aspect | OpenAPI | WAW |
|--------|---------|-----|
| **Purpose** | API documentation | Agent integration |
| **Discovery** | Often manual | Automatic |
| **Agent Focus** | No | Yes |
| **Human Focus** | Yes | Less |

### Relationship

**Similar but different goals**:
- OpenAPI: Human developers reading docs
- WAW: AI agents discovering services

**Could complement**:
- Generate WAW manifest from OpenAPI spec
- Generate OpenAPI docs from WAW manifest

---

## Service Mesh (Istio, Linkerd)

### Service Mesh vs WAW

| Aspect | Service Mesh | WAW |
|--------|--------------|-----|
| **Scope** | Internal microservices | Public services |
| **Discovery** | Service registry | HTTP manifest |
| **Security** | mTLS, network policies | HTTP auth |
| **Audience** | Ops teams | Developers & agents |

**Different layers**:
- Service Mesh: Infrastructure layer (internal)
- WAW: Application layer (external)

Not competitive—service mesh can run underneath WAW services.

---

## gRPC

### gRPC vs WAW

| Aspect | gRPC | WAW |
|--------|------|-----|
| **Protocol** | HTTP/2, Protocol Buffers | HTTP/1.1, JSON |
| **Performance** | Higher | Lower |
| **Simplicity** | Lower | Higher |
| **Browser Support** | Limited | Full |

### When to Use Each

**gRPC**: High-performance internal services  
**WAW**: Public agent-facing services

**Could combine**: WAW manifest pointing to gRPC endpoints

---

## Comparison Matrix

| Feature | WAW | MCP | Function Calling | OpenAPI | gRPC |
|---------|-----|-----|------------------|---------|------|
| **Auto-discovery** | ✅ | ⚠️ Config | ❌ | ⚠️ Manual | ⚠️ Registry |
| **Web-native** | ✅ | ❌ | ✅ | ✅ | ⚠️ |
| **Agent-first** | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Type safety** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Simple setup** | ✅ | ⚠️ | ✅ | ⚠️ | ❌ |
| **Performance** | ⚠️ | ✅ | ✅ | ⚠️ | ✅ |

---

## Use Case Fit

### WAW is Best For:

- Public web services agents can discover
- Service marketplaces and directories
- Standardized agent-to-service communication
- Gradual adoption (works alongside existing APIs)

### WAW is NOT For:

- Internal microservices (use service mesh)
- High-performance needs (consider gRPC)
- Desktop app integration (use MCP)
- Human API consumers (use OpenAPI)

---

## Adoption Strategy

### For Existing Services

**Don't throw away existing APIs**. Add WAW layer:

1. **Phase 1**: Create WAW manifest (30 mins)
2. **Phase 2**: Add manifest endpoint (10 mins)
3. **Phase 3**: Optionally adapt endpoints for WAW (varies)
4. **Done**: Service is now agent-discoverable

### For New Services

**Design with WAW from start**:

1. Define capabilities in manifest
2. Implement endpoints following spec
3. Validate with reference client
4. Deploy with manifest at standard location

---

## Future Convergence?

Potential future scenarios:

### Scenario 1: MCP + WAW Convergence
- MCP adds HTTP transport for remote services
- WAW adopts some MCP patterns
- Unified protocol emerges

### Scenario 2: WAW as MCP Extension
- WAW defined as MCP transport variant
- MCP tools can expose WAW services
- Shared schemas and conventions

### Scenario 3: Ecosystem Specialization
- MCP dominates desktop integration
- WAW dominates web services
- Both coexist peacefully

**Current stance**: Complementary protocols serving different needs.

---

## Summary

### Key Differentiators

**WAW is unique in**:
- HTTP-native service discovery
- Agent-first design
- Web service focus
- Simplicity of adoption

**WAW complements**:
- MCP (different scope)
- Function Calling (different layer)
- OpenAPI (different audience)

### When to Choose WAW

Choose WAW when building services that should be:
- Discoverable by any agent
- Accessible over standard HTTP
- Self-documenting via manifest
- Part of a service ecosystem

---

## Questions?

If you're unsure whether WAW fits your use case, consider:

1. Is this a web service? (Yes → WAW might fit)
2. Should agents discover it? (Yes → WAW might fit)
3. Do you want standard integration? (Yes → WAW might fit)
4. Is it for local desktop apps? (Yes → consider MCP instead)

Still unsure? Open a [GitHub Discussion](https://github.com/yourusername/waw/discussions).
