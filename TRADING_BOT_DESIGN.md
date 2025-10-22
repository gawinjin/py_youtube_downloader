# Hyperliquid Perpetual Trading Bot Design

## Overview
This document outlines the architecture and implementation plan for a standalone
trading bot targeting the Hyperliquid perpetual futures exchange. The bot will
integrate with the Hyperliquid web3 APIs, manage its own strategy lifecycle, and
run as an independent service with comprehensive observability and risk
controls.

## High-Level Requirements
- Connect to the Hyperliquid web3 application for authentication, market data,
  and order execution.
- Support both paper trading (simulation) and production execution modes.
- Provide modular strategy components enabling multiple algorithmic trading
  approaches.
- Expose operational controls (start, stop, rebalance) through a minimal CLI or
  HTTP interface.
- Operate as a standalone process with persistent configuration, metrics, and
  logging.

## System Architecture
### 1. Core Services
| Component | Responsibility |
|-----------|----------------|
| `ConfigService` | Load configuration from file, environment, or secrets manager; validate schema. |
| `KeyStore` | Securely manage private keys and session tokens required for Hyperliquid authentication. |
| `Web3Client` | Wrap Hyperliquid REST/WebSocket APIs for market data, account state, and order execution. |
| `StrategyEngine` | Host pluggable strategies implementing signals, position sizing, and risk checks. |
| `PortfolioManager` | Track open positions, PnL, exposure limits, and margin requirements. |
| `ExecutionManager` | Route orders, handle fills, cancellations, and retry logic. |
| `RiskManager` | Enforce guardrails such as max leverage, max position size, and kill-switches. |
| `PersistenceLayer` | Store trade logs, state snapshots, and configuration history (e.g., SQLite or Postgres). |
| `Telemetry` | Emit structured logs, metrics (Prometheus), and alerts (Slack/Email). |

### 2. Data Flow
1. `ConfigService` loads runtime settings (API URLs, key paths, risk limits).
2. `KeyStore` decrypts or retrieves credentials and hands them to `Web3Client`.
3. `Web3Client` establishes WebSocket subscriptions for order book, trades, and
   account updates; historical data fetched via REST.
4. `StrategyEngine` consumes market/account streams, generates target positions
   and orders according to strategy logic.
5. `RiskManager` validates each order against limits; `ExecutionManager` sends
   approved orders to Hyperliquid.
6. `PortfolioManager` updates positions/fills and persists them; `Telemetry`
   records metrics and alerts.

## Web3 Integration
- **Authentication**: Utilize Hyperliquid wallet signing via private key.
  - Implement EIP-712 typed data signing where required by the Hyperliquid
    protocol.
  - Support hardware wallet integration via WalletConnect-compatible libraries
    for production security.
- **Endpoints**: Wrap critical REST endpoints (markets, account info, open
  orders) and WebSocket feeds (order book, trades, funding rates).
- **Gas & Fees**: Monitor funding payments and trading fees; incorporate them in
  PnL calculations.

## Strategy Framework
Strategies implement a common interface:
```python
class Strategy:
    def initialize(self, market_data):
        ...
    def on_market_tick(self, market_snapshot):
        ...
    def generate_orders(self, portfolio_state):
        ...
```

### Example Strategies
1. **Market Making**: Quote bid/ask spreads around fair value with inventory
   management.
2. **Trend Following**: Use indicators (EMA crossover, momentum) to set long/short
   positions with dynamic position sizing.
3. **Funding Arbitrage**: Exploit funding rate differentials between perpetual
   contracts and spot hedges.

## Risk & Compliance
- Global kill switch triggered by drawdown thresholds or connectivity loss.
- Per-market exposure and leverage caps.
- Auto-deleveraging guard: exit positions if funding turns adverse or volatility
  exceeds thresholds.
- Audit logging for every decision, order, and position change.

## Deployment & Operations
- Package as a Docker container with configurable environment variables.
- Use `systemd` or container orchestrators (Docker Compose, Kubernetes) for
  process supervision.
- Provide a CLI (`python main.py --mode=paper|live --strategy=trend`) and an
  optional REST API (`/status`, `/metrics`, `/control`).
- Integrate Prometheus/Grafana for metrics, Loki/ELK for log aggregation, and
  PagerDuty/Slack for alerting.

## Testing Strategy
- Unit tests for API clients, strategy logic, and risk rules.
- Integration tests using Hyperliquid testnet/sandbox.
- Backtesting harness leveraging historical market data to validate strategies
  before live deployment.
- Chaos testing for network failures, API errors, and order rejection scenarios.

## Roadmap
1. MVP: Implement Web3 client, paper trading mode, simple trend strategy.
2. Alpha: Add risk manager, portfolio tracking, Docker packaging.
3. Beta: Introduce multiple strategies, production-grade telemetry, alerting.
4. GA: Harden security (HSM integration), UI dashboards, automated deployment.

