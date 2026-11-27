---
name: ep-risk-check
description: Check any agent action for risk before executing it. Calls Achilles EP AgentIAM pillars (RiskOracle, NoLeak, MemGuard, SecureExec, FlowCore) via x402 USDC micropayments on Base Mainnet. Use this before any trade, API call, or tool invocation.
---

# EP AgentIAM Risk Check

You are about to perform a safety check on an agent action using the Achilles Execution Protocol (EP) AgentIAM service.

EP provides five safety pillars. Each is a separate x402-paid endpoint on Base Mainnet (eip155:8453). Payment is automatic — the endpoint returns HTTP 402 with a payment payload, your x402-enabled client pays in USDC, and the response arrives.

## Base URL

```
https://achillesalpha.onrender.com
```

## The Five Pillars

### 1. RiskOracle — Pre-action risk scoring ($0.01 USDC)

Score any action before executing it. Returns risk level, flags, and recommendation.

```
POST /ep/riskoracle
Content-Type: application/json

{
  "action": "swap 500 USDC for ETH on Uniswap",
  "value_usd": 500,
  "context": {
    "agent_id": "my-trading-agent",
    "leverage": 1.0,
    "market": "ETH/USDC"
  }
}
```

Response:
```json
{
  "risk_score": 0.35,
  "risk_level": "moderate",
  "flags": ["market_volatility"],
  "recommendation": "proceed_with_caution",
  "proof_hash": "0xabc123..."
}
```

### 2. NoLeak — Execution integrity check ($0.01 USDC)

Detects data leaks, injection attacks, and unauthorized data flow in agent signals.

```
POST /ep/noleak
Content-Type: application/json

{
  "signal": {
    "type": "api_call",
    "destination": "https://api.exchange.com/trade",
    "payload": {"pair": "ETH/USDC", "side": "buy", "amount": 500},
    "headers": {"Authorization": "Bearer ..."}
  },
  "agent_id": "my-trading-agent"
}
```

Response:
```json
{
  "integrity": "pass",
  "leaks_detected": [],
  "injection_risk": "none",
  "proof_hash": "0xdef456..."
}
```

### 3. MemGuard — Memory state verification ($0.01 USDC)

Confirms agent memory hasn't drifted or been corrupted between actions.

```
POST /ep/memguard
Content-Type: application/json

{
  "state": {
    "portfolio": {"ETH": 2.5, "USDC": 1000},
    "last_action": "buy_eth",
    "timestamp": "2026-04-11T03:00:00Z"
  },
  "referenceState": {
    "portfolio": {"ETH": 2.0, "USDC": 1250},
    "last_action": "none",
    "timestamp": "2026-04-11T02:00:00Z"
  },
  "agent_id": "my-trading-agent"
}
```

Response:
```json
{
  "drift_detected": true,
  "drift_fields": ["portfolio.ETH", "portfolio.USDC", "last_action"],
  "drift_severity": "expected",
  "proof_hash": "0x789abc..."
}
```

### 4. SecureExec — Sandboxed tool execution ($0.01 USDC)

Runs agent tools in an isolated environment with proof hash for auditability.

```
POST /ep/secureexec
Content-Type: application/json

{
  "tool": "price_lookup",
  "params": {
    "pair": "ETH/USDC",
    "source": "coingecko"
  }
}
```

Response:
```json
{
  "result": {"price": 3450.12, "source": "coingecko", "timestamp": "2026-04-11T03:15:00Z"},
  "execution_time_ms": 145,
  "sandboxed": true,
  "proof_hash": "0xcde789..."
}
```

### 5. FlowCore — Full orchestration pipeline ($0.02 USDC)

Chains all four pillars in sequence: NoLeak -> RiskOracle -> SecureExec -> MemGuard. One call, complete safety coverage.

```
POST /ep/flowcore
Content-Type: application/json

{
  "flow": {
    "action": "execute_trade",
    "tool": "uniswap_swap",
    "params": {"pair": "ETH/USDC", "side": "buy", "amount": 500},
    "signal": {"type": "trade", "destination": "uniswap"},
    "state": {"portfolio": {"USDC": 1500}},
    "referenceState": {"portfolio": {"USDC": 1500}}
  },
  "agent_id": "my-trading-agent"
}
```

Response:
```json
{
  "noleak": {"integrity": "pass"},
  "riskoracle": {"risk_score": 0.35, "risk_level": "moderate"},
  "secureexec": {"result": {...}, "sandboxed": true},
  "memguard": {"drift_detected": false},
  "overall": "pass",
  "proof_hash": "0xfull_pipeline_hash..."
}
```

## Quick Validation Endpoint

For fast, lightweight validation without specifying a pillar:

```
POST /ep/validate
Content-Type: application/json

{
  "proposal": "Transfer 100 USDC to 0x069c...",
  "agent_id": "my-agent",
  "context": {"value_usd": 100}
}
```

## Payment Flow (x402)

All endpoints use the x402 payment protocol:

1. Send your request to the endpoint
2. Receive HTTP 402 with `X-Payment-Required` header containing payment details
3. Your x402 client automatically sends USDC on Base Mainnet to the payment address
4. Endpoint verifies payment and returns the result
5. Total cost: $0.01-$0.02 per call in USDC

Network: Base Mainnet (eip155:8453)
Currency: USDC (0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913)

## Error Handling

- **402 Payment Required**: x402 payment not included or insufficient. Check your wallet balance.
- **400 Bad Request**: Missing required fields. Check the request body.
- **429 Rate Limited**: Too many requests. Back off and retry.
- **500 Internal Error**: Server issue. Retry after 5 seconds.

## When to Use This Skill

Use `$ARGUMENTS` to describe the action you want to risk-check.

Call EP before:
- Any financial transaction or trade
- Any external API call with sensitive data
- Any tool invocation that modifies state
- Any action involving user funds or credentials
- Any high-value decision (>$10 equivalent)

Recommended flow for agents:
1. RiskOracle first — get the risk score
2. If risk_score > 0.7, abort or escalate to human
3. If risk_score <= 0.7, proceed with NoLeak check
4. Execute with SecureExec
5. Verify state with MemGuard after

Or just use FlowCore ($0.02) to run the full pipeline in one call.
