---
name: delphi-signal-fetch
description: Fetch real-time intelligence signals and query the DELPHI knowledge graph. Covers crypto, DeFi, AI agents, macro, and security events. All endpoints paid via x402 USDC micropayments on Base Mainnet.
---

# DELPHI Oracle Signal Fetch

You are about to query the DELPHI Oracle — a real-time AI-curated intelligence service covering crypto markets, DeFi protocols, AI agent ecosystems, macro events, and security threats. Updated every 15 minutes with 450+ signal types.

## Base URL

```
https://delphi-oracle.onrender.com
```

## Free Endpoints (No Payment Required)

### Signal Count — Check what's available

```
GET /v1/signals/count
```

Response:
```json
{
  "total": 847,
  "by_type": {
    "market/anomaly": 123,
    "security/exploit": 45,
    "defi/yield": 89,
    "ecosystem/new-agent": 67,
    "macro/rate-change": 34
  }
}
```

### Signal Types — List all categories

```
GET /v1/signals/types
```

Response:
```json
{
  "types": [
    "market/anomaly", "market/momentum", "market/whale-move",
    "security/exploit", "security/vulnerability", "security/rug-pull",
    "defi/yield", "defi/tvl-shift", "defi/liquidation",
    "ecosystem/new-agent", "ecosystem/partnership", "ecosystem/launch",
    "macro/rate-change", "macro/regulation", "macro/sentiment"
  ]
}
```

## Paid Endpoints (x402 USDC on Base Mainnet)

### Signal Query — Search signals by criteria ($0.002 USDC)

```
GET /v1/signals/query?type=security/exploit&severity=critical&limit=10
```

Parameters:
- `type` — signal category (e.g., "security/exploit", "market/anomaly")
- `severity` — filter by severity: critical, high, medium, low
- `keyword` — text search within signal content
- `limit` — max results (default 25)

Response:
```json
{
  "signals": [
    {
      "signal_id": "sig_abc123",
      "type": "security/exploit",
      "title": "Critical vulnerability in lending protocol XYZ",
      "severity": "critical",
      "confidence": 0.92,
      "source": "on-chain-monitor",
      "timestamp": "2026-04-11T02:45:00Z",
      "expires": "2026-04-11T14:45:00Z",
      "data": {
        "protocol": "XYZ Finance",
        "chain": "Base",
        "tvl_at_risk": 12500000,
        "exploit_type": "reentrancy",
        "recommendation": "withdraw_immediately"
      }
    }
  ]
}
```

### Latest Signals — Most recent across all types ($0.001 USDC)

```
GET /v1/signals/latest?limit=25
```

Returns the freshest signals regardless of type. Good for a general intelligence sweep.

### Deep Report — Full analysis on a topic ($0.05 USDC)

```
POST /v1/report
Content-Type: application/json

{
  "topic": "Base DeFi ecosystem security posture"
}
```

Returns a comprehensive intelligence report with sources, analysis, and recommendations.

## Knowledge Graph Endpoints

DELPHI maintains a temporal knowledge graph tracking entities (protocols, tokens, agents, people) and their evolving relationships.

### Entity Lookup — All relationships for an entity ($0.003 USDC)

```
GET /v1/graph/entity?name=Uniswap&direction=both
```

Parameters:
- `name` — entity name (required)
- `direction` — "outgoing", "incoming", or "both" (default: "both")

Response:
```json
{
  "entity": "Uniswap",
  "relationships": [
    {
      "predicate": "deployed_on",
      "object": "Base",
      "confidence": 1.0,
      "first_seen": "2024-03-01",
      "last_seen": "2026-04-11"
    },
    {
      "predicate": "competes_with",
      "object": "Aerodrome",
      "confidence": 0.85,
      "first_seen": "2024-06-15"
    }
  ]
}
```

### Graph Query — Search by relationship type ($0.005 USDC)

```
GET /v1/graph/query?predicate=deployed_on&object=Base
```

Parameters:
- `predicate` — relationship type (e.g., "deployed_on", "competes_with", "acquired_by")
- `subject` — source entity filter
- `object` — target entity filter

### Entity Timeline — Chronological history ($0.003 USDC)

```
GET /v1/graph/timeline?entity=Ethereum&limit=20
```

Returns all facts about an entity in chronological order — useful for understanding how relationships evolved.

### Contradictions — Conflicting intelligence ($0.005 USDC)

```
GET /v1/graph/contradictions?resolved=false&limit=10
```

Returns facts where DELPHI detected conflicting information from different sources. Critical for identifying misinformation or rapidly changing situations.

Response:
```json
{
  "contradictions": [
    {
      "entity": "XYZ Token",
      "fact_a": {"predicate": "partnership_with", "object": "Protocol A", "source": "twitter"},
      "fact_b": {"predicate": "no_partnership", "object": "Protocol A", "source": "official_blog"},
      "detected_at": "2026-04-11T01:30:00Z",
      "resolved": false
    }
  ]
}
```

## Payment Flow (x402)

All paid endpoints use the x402 payment protocol:

1. Send your request to the endpoint
2. Receive HTTP 402 with payment details in headers
3. Your x402 client sends USDC on Base Mainnet
4. Endpoint verifies payment and returns intelligence
5. Costs range from $0.001 to $0.05 per call

Network: Base Mainnet (eip155:8453)
Currency: USDC (0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913)

## Error Handling

- **402 Payment Required**: x402 payment not included. Fund your wallet with USDC on Base.
- **400 Bad Request**: Invalid query parameters.
- **404 Not Found**: Entity not in knowledge graph.
- **429 Rate Limited**: Back off and retry.

## When to Use This Skill

Use `$ARGUMENTS` to describe what intelligence you need.

Fetch DELPHI signals before:
- Making any trade or DeFi interaction (check security signals first)
- Evaluating a new protocol or token (entity lookup + timeline)
- Morning briefing / situational awareness (latest signals)
- Investigating suspicious activity (contradictions endpoint)
- Deep research on a topic (report endpoint)

Recommended agent workflow:
1. `/v1/signals/latest` — daily sweep of fresh intelligence
2. `/v1/signals/query?type=security` — check for active threats
3. `/v1/graph/entity?name=<target>` — deep dive on anything you're about to interact with
4. `/v1/graph/contradictions` — verify nothing conflicting exists
5. Combine with EP RiskOracle before executing any action based on signals

## Example: Full Agent Safety Loop

```
1. Fetch latest DELPHI signals → identify opportunity
2. Query knowledge graph for target entity → understand context
3. Check contradictions → verify intelligence consistency
4. Run EP RiskOracle on proposed action → get risk score
5. If safe, execute via EP SecureExec → sandboxed execution
6. Verify state with EP MemGuard → confirm no drift
```

Total cost for full loop: ~$0.04 USDC. That's the price of one safe, informed agent action.
