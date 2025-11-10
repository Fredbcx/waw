# WAW Architecture

## Overview

WAW follows a client-server architecture with three main components:

1. **Services** (servers) expose capabilities via manifests
2. **Agents** (clients) discover and invoke capabilities
3. **Manifests** describe service capabilities

## System Architecture

![Architecture Overview](../arc.jpg)


#### Optional Future Components (shown with dashed lines)
```
┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐
│              WAW REGISTRY (Future)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │  Service     │  │  Search      │  │  Rankings    │ │
│  │  Index       │  │  Engine      │  │  & Reviews   │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘
                           ▲
                           │ Agents discover via
                           │ (when ecosystem scales)

┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐
│          x402 PAYMENT NETWORK (Optional)              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │  Wallet      │  │  Verification│  │  Settlement  │ │
│  │  Service     │  │  Service     │  │  Service     │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘
```

## Component Details

### Agent (Client)

**Responsibilities**:
- Discover service manifests
- Validate manifests against schema
- Invoke service capabilities
- Handle responses and errors

**Key Classes**:
- `WAWClient`: Main client interface
- `ManifestCache`: Caching layer
- `SchemaValidator`: JSON Schema validation

### Service (Server)

**Responsibilities**:
- Serve manifest at standard location
- Implement capability endpoints
- Validate inputs
- Return standardized responses

**Key Components**:
- Discovery endpoint (`/agent-manifest.json`)
- Capability endpoints (`/api/agent/{id}/{capability}`)
- Business logic layer

### Manifest

**Purpose**: Machine-readable service description

**Contains**:
- Service metadata
- Agent definitions
- Capability schemas
- Pricing information
- Authentication requirements

## Data Flow

### Discovery Flow

```
1. Agent needs service
2. Agent constructs discovery URLs
3. Agent requests manifest via HTTP GET
4. Service returns manifest JSON
5. Agent validates manifest schema
6. Agent caches manifest
```

### Invocation Flow

```
1. Agent selects capability from manifest
2. Agent validates input parameters
3. Agent constructs HTTP POST request
4. Agent adds authentication if required
5. Agent sends request to service
6. Service validates input
7. Service executes capability
8. Service returns result
9. Agent validates output
10. Agent processes result
```

## Layers

### Layer 1: Transport (HTTP)
- Standard HTTP/HTTPS
- GET for discovery
- POST for invocation

### Layer 2: Discovery & Capability
- Manifest format (JSON)
- Schema validation (JSON Schema)
- Standard locations

### Layer 3: Communication
- Request/response format
- Header conventions
- Error handling

### Layer 4: Agent Intelligence
- Planning and reasoning
- Multi-service orchestration
- Error recovery

## Scalability Considerations

### Caching
- Manifest caching (agent-side)
- Response caching (service-side)
- CDN for manifests

### Load Balancing
- Standard HTTP load balancing
- Stateless design supports horizontal scaling

### Rate Limiting
- Per-agent rate limiting
- Per-capability quotas
- Standard HTTP 429 responses

## Security Architecture

### Transport Security
- TLS/HTTPS required for production
- Certificate validation

### Authentication
- Pluggable auth mechanisms
- Support for API keys, OAuth2, JWT

### Authorization
- Service-level access control
- Capability-level permissions

### Input Validation
- Schema-based validation
- Sanitization and escaping
- Size limits

## Extensibility

### Adding New Capabilities
1. Update manifest
2. Implement endpoint
3. Deploy

### Evolution
- Semantic versioning
- Backwards compatibility within major version
- Graceful degradation

## Deployment Patterns

### Simple Deployment
```
┌──────────────┐
│   Service    │
│  (Manifest   │
│  + Endpoints)│
└──────────────┘
```

### With Registry
```
┌─────────────┐     registers     ┌─────────────┐
│   Service   │──────────────────>│   Registry  │
└─────────────┘                   └─────────────┘
                                         │
                                         │ discovers
                                         ▼
                                  ┌─────────────┐
                                  │    Agent    │
                                  └─────────────┘
```

### Multi-Service Orchestration
```
┌───────────────┐
│    Agent      │
│ (Orchestrator)│
└───────────────┘
       │
       ├────────> Service A
       ├────────> Service B
       └────────> Service C
```

## Performance Considerations

### Latency
- HTTP overhead
- Network round trips
- Validation time

### Optimization Strategies
- Manifest caching
- Connection pooling
- Batch operations (future)

### Monitoring
- Request latency
- Error rates
- Discovery success rate
- Schema validation failures


## Future Components

### Registry Service (Inevitable Evolution)

As WAW adoption grows, registry services will naturally emerge:

**What Registries Provide:**
- Searchable index of WAW services
- Discovery by capability type ("find weather services")
- Quality metrics (uptime, response time, reviews)
- Service categorization and tagging

**Architecture Pattern:**
```
Agent → Registry → Search → Returns: List of matching services
Agent → Pick one → Fetch manifest → Invoke capability
```

**Why Registry is Separate from WAW:**
- WAW = how agents talk to services
- Registry = how agents find services to talk to
- Separation allows multiple competing registries
- No single point of control

**Analogy:**
- HTTP = protocol for web communication
- Google = one registry/search engine for the web  
- WAW = ecosystem of protocols for agent-service communication
- Future WAW registries = search engines for agent services

**Implementation Notes:**
The WAW is designed to be registry-agnostic. Services can be:
- Listed in multiple registries
- Self-promoted through other channels
- Discovered through direct URL sharing
- Found via DNS records (.well-known convention)