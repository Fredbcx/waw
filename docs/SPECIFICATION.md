# WAW Specification

**Version**: 1.0  
**Status**: Draft (Community Validation)  
**Last Updated**: 2025-11-01

## Abstract

The World Agent Web (WAW) defines a standardized method for AI agents to discover and interact with web services. This specification describes the manifest format, discovery mechanism, invocation protocol, and error handling conventions.

## 1. Introduction

### 1.1 Scope and Terminology

**WAW Ecosystem** consists of three protocols:

1. **HADP (HTTP Agent Discovery Protocol)**
   - How agents discover services
   - Manifest location conventions (/.well-known/agent-manifest.json)
   - Discovery algorithm

2. **ACDL (Agent Capability Description Language)**  
   - JSON-based manifest format
   - Capability description schemas
   - Type system (JSON Schema)

3. **AWCP (Agent-Web Communication Protocol)**
   - HTTP-based invocation format
   - Request/response conventions
   - Error handling standards

This specification covers all three protocols.

### 1.2 Motivation

As AI agents become more capable, they need standardized ways to:
- Discover available services on the web
- Understand service capabilities without prior knowledge
- Invoke services with type-safe parameters
- Handle errors consistently across services

### 1.3 Design Goals

- **Simplicity**: Use standard HTTP and JSON
- **Discoverability**: Services self-describe capabilities
- **Type Safety**: JSON Schema validation
- **Extensibility**: Support future enhancements
- **Compatibility**: Work with existing web infrastructure

### 1.4 Non-Goals

- Replace existing protocols (HTTP, REST)
- Define agent-to-agent communication
- Specify agent internal architecture
- Mandate specific authentication methods

## 2. Terminology

### 2.1 Definitions

- **Agent**: An AI system capable of making decisions and taking actions
- **Service**: A web endpoint exposing capabilities to agents
- **Manifest**: A JSON document describing service capabilities
- **Capability**: A single function or action a service can perform
- **Discovery**: The process of finding and parsing manifests
- **Invocation**: The process of calling a service capability

### 2.2 Key Concepts

- **Agent Manifest**: The core data structure describing a service
- **Discovery Protocol**: How agents find manifests
- **Invocation Protocol**: How agents call services
- **Schema Validation**: Type checking using JSON Schema

## 3. Agent Manifest Format

### 3.1 Structure

An agent manifest is a JSON document with the following structure:

```json
{
  "version": "1.0",
  "metadata": { ... },
  "agents": [ ... ]
}
```

### 3.2 Root Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `version` | string | Yes | WAW version (e.g., "1.0") |
| `metadata` | object | Yes | Service metadata |
| `agents` | array | Yes | List of available agents |

### 3.3 Metadata Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Human-readable service name |
| `description` | string | Yes | Service description |
| `provider` | string | No | Organization/person providing service |
| `contact` | string (email) | No | Contact email |
| `terms_of_service` | string (URL) | No | Terms of service URL |
| `privacy_policy` | string (URL) | No | Privacy policy URL |

### 3.4 Agent Definition

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Unique identifier (lowercase, hyphens) |
| `type` | string | Yes | Agent type: "query", "action", "subscription" |
| `name` | string | Yes | Human-readable name |
| `description` | string | Yes | What the agent does |
| `endpoint` | string (URL) | Yes | Base URL for invocations |
| `capabilities` | array | Yes | List of capabilities |
| `pricing` | object | Yes | Pricing model |
| `authentication` | object | Yes | Authentication method |

### 3.5 Agent Types

- **query**: Read-only operations, no side effects
- **action**: Operations that modify state
- **subscription**: Long-running operations with updates

### 3.6 Capability Definition

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Capability identifier |
| `description` | string | Yes | What the capability does |
| `input_schema` | object | Yes | JSON Schema for input |
| `output_schema` | object | Yes | JSON Schema for output |
| `constraints` | object | No | Additional constraints |

### 3.7 Pricing Models

```json
// Free
{"type": "free"}

// Fixed price
{"type": "fixed", "amount": 10.00, "currency": "USD"}

// Per-call micropayment
{"type": "x402", "per_call": 0.001, "currency": "USDC"}

// Usage-based
{"type": "usage", "rates": [...]}
```

#### x402 Micropayments (Advanced)

For services requiring per-call micropayments:
```json
{
  "pricing": {
    "type": "x402",
    "per_call": 0.001,
    "currency": "USDC",
    "payment_endpoint": "https://pay.example.com/verify"
  }
}
```

**How it works:**
1. Agent prepares cryptographic payment proof
2. Proof included in `X-Payment` header
3. Service verifies proof with payment network
4. If valid, service executes and charges agent's wallet

**Benefits:**
- Instant micropayments (no subscriptions)
- Agent can use any service without pre-registration
- Automatic billing, no manual invoicing
- Enables AI agent economy at scale

**Use cases:**
- Premium API access (weather, maps, data)
- Compute-intensive services (AI models, rendering)
- Per-query information services (legal, financial)

### 3.8 Authentication Methods

```json
// No authentication
{"type": "none"}

// API Key
{"type": "api_key", "header": "X-API-Key"}

// OAuth2
{"type": "oauth2", "authorization_url": "https://..."}

// JWT
{"type": "jwt"}
```

## 4. Discovery Protocol

### 4.1 Overview

Agents discover services by requesting manifests from well-known locations.

### 4.2 Discovery Locations

Agents MUST attempt the following locations in order:

1. `https://example.com/agent-manifest.json`
2. `https://example.com/.well-known/agent-manifest.json`

### 4.3 Discovery Sequence Diagram

![Discovery Sequence Diagram](Discovery_Sequence_Diagram.jpg)


### 4.4 Discovery Algorithm

```
DISCOVER_MANIFEST(url):
  attempts = [
    url + "/agent-manifest.json",
    url + "/.well-known/agent-manifest.json"
  ]
  
  FOR EACH attempt_url IN attempts:
    response = HTTP_GET(attempt_url)
    IF response.status == 200:
      manifest = PARSE_JSON(response.body)
      IF VALIDATE_SCHEMA(manifest):
        RETURN manifest
      END IF
    END IF
  END FOR
  
  RETURN null
```

### 4.5 HTTP Requirements

- Method: `GET`
- Headers: `Accept: application/json`
- Status: `200 OK` for success
- Content-Type: `application/json`

### 4.6 Caching

Agents MAY cache manifests. Services SHOULD set appropriate cache headers:

```
Cache-Control: public, max-age=3600
ETag: "version-hash"
```

## 5. Invocation Protocol

### 5.1 Overview

Once a manifest is discovered, agents invoke capabilities via HTTP POST.

### 5.2 Invocation Sequence Diagram

![Invocation Sequence Diagram](Invocation_Sequence_Diagram.jpg)

### 5.3 Request Format

```http
POST {agent.endpoint}/{capability.id}
Content-Type: application/json
X-WAW-Version: 1.0
X-WAW-Agent-Id: {agent.id}
X-WAW-Capability-Id: {capability.id}
[Authorization: ...]

{
  "params": {
    ...input parameters...
  }
}
```

### 5.4 Required Headers

| Header | Value | Description |
|--------|-------|-------------|
| `Content-Type` | `application/json` | Request body format |
| `X-WAW-Version` | `1.0` | WAW version |
| `X-WAW-Agent-Id` | string | Agent identifier |
| `X-WAW-Capability-Id` | string | Capability identifier |

### 5.5 Optional Headers

| Header | Description |
|--------|-------------|
| `Authorization` | Authentication credentials |
| `X-Payment` | Payment proof (for x402) |
| `X-WAW-Session-Id` | Session tracking |

### 5.6 Request Body

The request body MUST contain a `params` object that conforms to the capability's `input_schema`.

### 5.7 Response Format (Success)

```http
HTTP/1.1 200 OK
Content-Type: application/json
X-WAW-Version: 1.0
X-WAW-Execution-Time: 145

{
  "result": {
    ...output matching output_schema...
  },
  "metadata": {
    "execution_time": 145,
    "cost_incurred": "0.01 USDC"
  }
}
```

### 5.8 Response Format (Error)

```http
HTTP/1.1 4xx/5xx
Content-Type: application/json

{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable description",
    "details": {...}
  }
}
```

### 5.9 Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created (for actions) |
| 400 | Bad Request (validation failure) |
| 401 | Unauthorized |
| 402 | Payment Required |
| 403 | Forbidden |
| 404 | Not Found |
| 429 | Too Many Requests |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

## 6. Error Handling

### 6.1 Error Object

All errors MUST include:

```json
{
  "error": {
    "code": "MACHINE_READABLE_CODE",
    "message": "Human-readable description"
  }
}
```

### 6.2 Standard Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `MANIFEST_NOT_FOUND` | 404 | Manifest not at expected location |
| `INVALID_REQUEST` | 400 | Malformed request |
| `MISSING_PARAMETER` | 400 | Required parameter not provided |
| `INVALID_PARAMETERS` | 400 | Parameters fail schema validation |
| `CAPABILITY_NOT_FOUND` | 404 | Requested capability doesn't exist |
| `AUTHENTICATION_REQUIRED` | 401 | Authentication missing |
| `INSUFFICIENT_FUNDS` | 402 | Payment required |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server-side error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily down |

## 7. Schema Validation

### 7.1 Manifest Validation

All manifests MUST be validated against the manifest JSON Schema before use.

Schema location: `/schemas/manifest-schema.json`

### 7.2 Input Validation

Agents SHOULD validate parameters against `input_schema` before sending requests.

Services MUST validate incoming parameters and return `INVALID_PARAMETERS` error if validation fails.

### 7.3 Output Validation

Services SHOULD ensure responses match `output_schema`.

Agents MAY validate responses but SHOULD handle schema evolution gracefully.

## 8. Security Considerations

### 8.1 Transport Security

- Production deployments MUST use HTTPS
- Manifests SHOULD be served over HTTPS
- Services SHOULD validate TLS certificates

### 8.2 Authentication

Services SHOULD implement appropriate authentication:

- Public data: `type: none`
- Private data: API keys, OAuth2, or JWT
- Sensitive operations: Strong authentication required

### 8.3 Authorization

Services MUST implement authorization checks:

- Verify user has permission to invoke capability
- Implement rate limiting
- Log access for audit

### 8.4 Input Validation

Services MUST validate all inputs:

- Check against JSON Schema
- Sanitize strings to prevent injection
- Validate file uploads
- Check size limits

### 8.5 Privacy

Services handling personal data MUST:

- Comply with applicable privacy laws (GDPR, CCPA)
- Provide privacy policy URL in metadata
- Implement data deletion requests
- Secure data in transit and at rest

## 9. Versioning

### 9.1 WAW Version

Current version: `1.0`

Format: `MAJOR.MINOR`

- MAJOR: Breaking changes
- MINOR: Backwards-compatible additions

### 9.2 Manifest Version

Manifests specify WAW version in root `version` field.

### 9.3 Compatibility

Agents SHOULD support multiple WAW versions when possible.

Services SHOULD maintain backwards compatibility within same MAJOR version.

## 10. Extensibility

### 10.1 Custom Fields

Implementations MAY add custom fields to manifest using vendor prefixes:

```json
{
  "x-vendor-custom-field": "value"
}
```

### 10.2 Future Extensions

Reserved for future use:

- Streaming responses (subscriptions)
- Webhooks and callbacks
- GraphQL-style field selection
- Batching multiple operations

## 11. Implementation Guidelines

### 11.1 For Service Providers

1. Create agent manifest
2. Validate against schema
3. Implement discovery endpoints
4. Implement capability endpoints
5. Add comprehensive error handling
6. Document authentication requirements
7. Test with reference client

### 11.2 For Agent Developers

1. Implement discovery algorithm
2. Validate discovered manifests
3. Validate inputs before invocation
4. Handle all error codes
5. Implement authentication flows
6. Cache manifests appropriately
7. Respect rate limits

## 12. References

- JSON Schema: https://json-schema.org/
- HTTP/1.1: RFC 7231
- Well-Known URIs: RFC 8615
- OAuth 2.0: RFC 6749

## Appendix A: Complete Example

See `/docs/EXAMPLES.md` for complete working examples.

## Appendix B: JSON Schema

See `/schemas/manifest-schema.json` for the complete schema definition.

---

**Note**: This specification is subject to change during the community validation phase.
