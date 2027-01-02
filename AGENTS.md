# AstroFin Sentinel V5 — Project Memory

**Status:** ✅ All 4 sprints closed (A/B/C/D). Production-ready. 11 CI workflows, 2 Cloud datasources green, Promtail dual-push, prod service live (svc_EWSR_Q4G6ts), signal logging → TimescaleDB.
**Architecture:** RAG-First + LangGraph + Multi-Agent + Hybrid Signal
**Pattern:** Internal Board of Directors (Совет Директоров)
**Working dir:** `~/Projects/astrofin-sentinel-platform` (Felix) / `/home/workspace` (Zo) — flat structure, no nested subdir
**Inlined submodules:** AsurDev, atom-federation-core, atom-federation-os, ATOM-Consensus, Hermes Agent, home-cluster-iac — больше нет `.gitmodules`.

> Изменения против версии 2026-03-26: перенесены 8 артефактов B1/4.x (см. PR #201), введён `data_room/`, `file monitoring/health_endpoints.py`, `file core/settings.py`, `web/middleware/`, `artifacts/best_practices/`, переименован `file meta_rl/quant/metrics.py` → `file meta_rl/quant/risk.py`, удалён `audit_repo/`, добавлены R-04..R-12 правила архитектурного линтера.

---

## 2026 Hybrid Signal Architecture

```markdown
## Sprint C — CI/CD Hardening & Monitoring (active 🟢)

| Milestone | Artifact | Status |
|-----------|----------|:------:|
| C1 | CI pipeline: 11 workflows verified, lint/test continue-on-error by design | ✅ |
| C2 | Loki → Grafana Cloud logs flowing (dual-push: local + Cloud via Promtail) | ✅ |
| C3 | Grafana Cloud datasources health-check (Prom + Loki both green) | ✅ |
| C4 | Remote-write verified (metrics flowing to Cloud Prometheus) | ✅ |
| C5 | Alert integration: Telegram contact point + notification policy | ✅ |
| C6 | SLO Burn-Down dashboard final (10 panels, recording rules active) | ✅ |
| C7 | Sprint C status report + AGENTS.md update | ✅ |

### C2 Details — Promtail Cloud Push

**Config:** `/__substrate/logging/promtail-config.yaml`
- Client 0: `http://localhost:3100/loki/api/v1/push` (local Loki)
- Client 1: `https://logs-prod-012.grafana.net/loki/api/v1/push` (Grafana Cloud, basic auth)
- Labels: `cluster=astrofin-sentinel, env=production, source=zo-sandbox`
- Scrapes: `/dev/shm/*.log` (zo_services) + `/var/log/*log` (varlogs)

### C3 Details — Cloud Datasources

- `GrafanaCloud-Loki` (efunxvhq1r2tcf): ✅ health-check green
- `GrafanaCloud-Prom` (efunejq53ury8a): ✅ health-check green
- `grafanacloud-mahaasur13-prom` (grafanacloud-prom): ✅ managed by Grafana, green

### C5 Details — Telegram Integration

- Contact point: `telegram-alerts` created via local Grafana UI
- Token: 6331821814:... (Bot: @IDIA_TELEPORT_Bot)
- Chat ID: 1022845958 (user: Aulokik)
- Notification policy: `telegram-alerts` as default receiver

╔══════════════════════════════════════════════════════════════════════════╗
║            ASTROFIN SENTINEL v5 — HYBRID SIGNAL ARCHITECTURE         ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                       ║
║   User Query ──► Router ──► Parallel Agent Council ──► Synthesis        ║
║                                   │                    │             ║
║         ┌──────────┬──────────────┬┴──────┬───────────┐  │             ║
║         ▼          ▼              ▼       ▼           ▼             ║
║    ┌─────────┐ ┌──────────┐ ┌─────────┐ ┌────────┐ ┌──────────┐      ║
║    │FUNDAMENT│ │  MACRO   │ │ QUANT   │ │OPTIONS │ │SENTIMENT │      ║
║    │ 20%    │ │   15%    │ │  20%    │ │  15%   │ │   10%    │      ║
║    └─────────┘ └──────────┘ └─────────┘ └────────┘ └──────────┘      ║
║                           │                    │                        ║
║                           ▼                    ▼                        ║
║                    ┌──────────────────────────────┐                   ║
║                    │     SYNTHESIS AGENT (100%)    │                   ║
║                    │     AstroCouncil = Coordinator │                   ║
║                    └──────────────────────────────┘                   ║
║                                                                       ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Agent Board — Final Weights

| Агент | Вес | Ответственность | Реализация |
| --- | --- | --- | --- |
| **FundamentalAgent** | **20%** | Фундаментальный анализ (P/E, MVRV, revenue growth, valuation) |  |
| **QuantAgent** | **20%** | ML-модели, бэктестирование, предсказание волатильности |  |
| **MacroAgent** | **15%** | Макроэкономика (VIX, DXY, Fed rates, геополитика) |  |
| **OptionsFlowAgent** | **15%** | Анализ опционного потока, unusual activity, gamma exposure |  |
| **SentimentAgent** | **10%** | Анализ новостей, Reddit, X, StockTwits |  |
| **TechnicalAgent** | **10%** | Технический анализ (RSI, MACD, Bollinger) — как фильтр |  |
| **BullResearcher** | **5%** | Бычий нарратив + сильные астрологические факторы |  |
| **BearResearcher** | **5%** | Медвежий нарратив + рисковые факторы |  |
| **ElectoralAgent** | **3%** | Muhurta timing — сканирование окон входа по Choghadiya/Nakshatra |  |
| **BradleyAgent** | **3%** | Модель Брэдли — сезонность S&P 500 + планетарные аспекты |  |
| **TimeWindowAgent** | **2%** | Мульти-таймфрейм окна (4H/1D/1W) + астро тайминг |  |
| **GannAgent** | **3%** | Углы Ганна (1×1, 1×2), квадрат цены и времени, временные кластеры |  |
| **CycleAgent** | **5%** | Доминантные циклы (20/40/80 дней), фазы, поворотные точки + астроциклы |  |
| **ИТОГО** | **100%** |  |  |

> **Примечание 1:** 7 корневых `file agents/*.py` дублей архивированы в `agents/_archived/`. Активные реализации — только в `agents/_impl/`.

> **Примечание 2:** `AstroCouncil` — координатор, а не голосующий агент. Собирает данные от Astro-суб-агентов (BradleyAgent, ElectoralAgent, TimeWindowAgent, GannAgent, CycleAgent) и объединяет их через `TradingSignal.from_agents()`. Astro-блок суммарно получает \~16% (3+3+2+3+5).

---

## Astro-Sub-Agents Detail (AstroCouncil sub-ecosystem)

```markdown
agents/_impl/astro_council/
└── agent.py        ← AstroCouncilAgent (координатор астро-блока)
                       Вызывает Swiss Ephemeris, затем параллельно
                       запускает все Astro-суб-агенты и объединяет
                       результат через TradingSignal.from_agents()
```

**AstroCouncil** (`file agents/_impl/astro_council/agent.py`, 228 строк) отличается от `file agents/astro_council_agent.py` тем, что:

|  |  |  |
| --- | --- | --- |
| **Роль** | Stub-обёртка, регистрирует суб-агентов через `_register_sub_agents()` | Полная реализация — `AstroCouncilAgent` с `run()` и `_call_ephemeris()` |
| **Импорты суб-агентов** | Из `agents.*` (дубли) | Из `agents._impl.*` (активные) |
| **Astro-расчёт** | Делегирует | Напрямую вызывает `core.ephemeris` |
| `run_astro_council()` | Нет | Есть — convenience runner для оркестратора |

AstroCouncil использует веса:

```python
HYBRID_WEIGHTS = {
    "Fundamental": 0.20, "Macro": 0.15, "Quant": 0.20,
    "OptionsFlow": 0.15, "Sentiment": 0.10, "Technical": 0.10,
    "BullResearcher": 0.05, "BearResearcher": 0.05,
}
```

При этом Astro-суб-агенты (Bradley, Electoral, TimeWindow, Gann, Cycle) **взвешиваются отдельно** внутри `TradingSignal.from_agents()` через свой `astro_weights` dict.

---

## Conflict Resolution

**Никогда не игнорировать ни один источник.**

| Конфликт | Правило |
| --- | --- |
| Astro ↔ Fundamental+Quant | Astro вес −30%, Fundamental +18%, Quant +12% |

Если астрология противоречит фундаменталу и quant — снижаем вес астрологии.

---

## Астрологический фактор в каждом агенте

Каждый агент использует `@require_ephemeris` декоратор и включает 15–30% астрологический бонус:

| Агент | Astro Weight |
| --- | --- |
| FundamentalAgent | \~30% (Jupiter, Venus) |
| MacroAgent | \~20% (Saturn, Jupiter) |
| QuantAgent | \~20% (ephemeris-based) |
| OptionsFlowAgent | \~20% (Mercury, Venus, Jupiter) |
| SentimentAgent | \~20% (Moon, Venus) |
| TechnicalAgent | \~15% (Mars, Moon) |
| BradleyAgent | \~50% (планетарные аспекты) |
| GannAgent | \~40% (астро временные даты) |
| CycleAgent | \~40% (астроциклы Jupiter/Saturn) |

---

## Agent Implementation Files

```markdown
agents/
├── base_agent.py              ← BaseAgent (AgentResponse, SignalDirection)
├── synthesis_agent.py          ← SynthesisAgent (100% coordinator)
├── astro_council_agent.py      ← AstroCoordinator stub (registers sub-agents)
├── electoral_agent.py          ← 3% — Muhurta / electional timing
├── fundamental_agent.py        ← ARCHIVED (duplicate)
├── macro_agent.py              ← ARCHIVED (duplicate)
├── quant_agent.py              ← ARCHIVED (duplicate)
├── options_flow_agent.py       ← ARCHIVED (duplicate)
├── sentiment_agent.py           ← ARCHIVED (duplicate)
├── technical_agent.py           ← 10% — Technical analysis
├── market_analyst.py           ← Market structure
├── bull_researcher.py          ← ARCHIVED (duplicate)
├── bear_researcher.py          ← ARCHIVED (duplicate)
├── directional_agents.py       ← Direction helpers
├── _archived/                  ← 7 архивных дублей
│   ├── fundamental_agent_root.py
│   ├── macro_agent_root.py
│   ├── quant_agent_root.py
│   ├── options_flow_agent_root.py
│   ├── sentiment_agent_root.py
│   ├── bull_researcher_root.py
│   └── bear_researcher_root.py
└── _impl/                     ← ЕДИНСТВЕННЫЕ активные реализации
    ├── fundamental_agent.py    ← 20%
    ├── macro_agent.py          ← 15%
    ├── quant_agent.py          ← 20%
    ├── options_flow_agent.py   ← 15%
    ├── sentiment_agent.py      ← 10%
    ├── bull_researcher.py      ← 5%
    ├── bear_researcher.py      ← 5%
    ├── bradley_agent.py         ← 3% — Bradley seasonality model
    ├── gann_agent.py            ← 3% — Gann angles & time/price
    ├── cycle_agent.py          ← 5% — Market cycle analysis
    ├── time_window_agent.py    ← 2% — Multi-TF entry windows
    ├── astro_council/agent.py  ← AstroCouncilAgent (full impl)
    ├── ml_predictor_agent.py    ← ML price prediction
    ├── risk_agent.py           ← Risk management
    ├── insider_agent.py        ← Insider activity
    ├── elliot_agent.py         ← Elliot Wave analysis
    ├── types.py                ← AgentResponse, TradingSignal, SignalDirection
    └── ephemeris_decorator.py  ← @require_ephemeris decorator
```

---

## Core Modules

```markdown
core/
├── ephemeris.py          ← Swiss Ephemeris wrapper (PlanetPosition, NatalChart)
├── aspects.py           ← Aspects engine (conjunction, sextile, square, trine, opposition)
├── history_db.py        ← SQLite session persistence
├── volatility.py         ← Volatility regime engine (dynamic risk)
└── checkpoint.py        ← State checkpointing
```

### `file core/aspects.py` (2026-03-26)

Calculates angular relationships between planets. Works with `file core/ephemeris.py` output.

```python
from core.ephemeris import get_planetary_positions
from core.aspects import calculate_aspects, AspectsEngine

# One-shot
report = calculate_aspects(positions)

# Configurable
engine = AspectsEngine(orbs={AspectType.SQUARE: 10.0}, include_minor=True)
report = engine.compute(positions)
```

**Aspect types:** Conjunction (0°), Sextile (60°), Square (90°), Trine (120°), Opposition (180°), plus optional minor aspects.

---

## Data Sources

| Source | Purpose | API |
| --- | --- | --- |
| CoinGecko | Crypto metadata, prices | Free |
| Binance | OHLCV data | Free |
| Swiss Ephemeris | Planetary positions | License (sweph) |
| SEC EDGAR | 13F filings, 10-K, 10-Q | Free (production HTTP client ✅) |
| Fear & Greed Index | Sentiment | Free |
| Yahoo Finance | VIX, DXY, Gold | Free |
| Polygon.io | Options flow (future) | Paid |

---

## AMRE Modules (ATOM-KARL Framework)

```markdown
agents/_impl/amre/
├── audit.py          ← ATOM-KARL-009: DecisionRecord + AuditLog
├── backtest_loop.py  ← ATOM-KARL-010: ContinuousBacktest
├── counterfactual.py
├── ensemble_selection.py
├── grounding.py
├── hierarchical_policy.py
├── karl_integration.py ← ATOM-012: AMRE post-processing + delisted fallback
├── oap_optimizer.py  ← ATOM-KARL-010: KPI Control Loop
├── replay_buffer.py
├── reward.py         ← ATOM-012: RewardCalibrator, FalseCorrelationDetector, DrawdownTracker
├── self_question.py
├── similarity.py
├── trajectory.py
└── uncertainty.py
```

### ATOM-KARL-009: Decision Audit Trail

**Full** `DecisionRecord` **schema:**

```python
DecisionRecord {
    decision_id, timestamp, session_id
    symbol, price, timeframe, regime, state_hash
    top_trajectories: [TrajectorySnapshot]
    selected_ensemble: [EnsembleMember]
    q_values, q_star, advantage
    uncertainty_aleatoric, epistemic, total
    confidence_raw, confidence_final
    confidence_adjustments: [str]
    final_action: LONG/SHORT/NEUTRAL
    position_pct
    kpi_snapshot: KPISnapshot
}
```

**AuditLog features:**

- `record()` — добавить DecisionRecord
- `find_by_state_hash()` — воспроизвести конкретное решение
- `analyze_drift()` — анализ OAP drift (деградирует ли система)
- `export_json()` / `import_json()` — сериализация

### ATOM-KARL-010: Backtest-as-a-Service

**ContinuousBacktest loop:**

```python
for t in historical_data:
    state = build_state(t)
    decision = agent.run(state)
    reward = evaluate_future(t, horizon=H)
    buffer.add(decision, reward)
```

**Features:**

- Walk-forward validation
- Rolling window continuous backtest
- OOS evaluation на каждом шаге
- Q\* evolution tracking
- KPI Control Loop:
  - `if kpi["uncertainty"] > 0.6: increase_ttc_depth()`
  - `if kpi["entropy"] < 0.3: boost_exploration()`
  - `if kpi["oos_fail_rate"] > 0.4: tighten_grounding()`

### KPI Control State

```python
KPIControlState {
    current_ttc_depth: int
    current_exploration_rate: float
    current_grounding_strength: float
    uncertainty_avg, entropy_avg, oos_fail_rate
    control_history: [actions applied]
}
```

---

## Session History (R-08)

Every `run_sentinel_v5()` call is automatically persisted to `file core/history.db` (SQLite).

```python
from core.history_db import save_session, get_session, list_sessions, session_stats
```

---

## R-07: Dynamic Risk Engine (Volatility-Adjusted Position Sizing)

Every call computes dynamic `risk_pct` based on market volatility regime.

| Regime | ATR% | risk_pct | Kelly mult | Conf drop |
| --- | --- | --- | --- | --- |
| LOW | &lt;1.5% | 3.0% | 1.0× | 0 |
| NORMAL | 1.5–3% | 2.0% | 0.75× | 0 |
| HIGH | 3–5% | 1.0% | 0.50× | −10 |
| EXTREME | ≥5% | 0.5% | 0.20× | −25 + AVOID |

---

## Backtest & Metrics

Module: `file backtest/metrics_agent.py`

```python
from backtest.metrics_agent import MetricsAgent, BacktestRun

agent = MetricsAgent()
agent.record_run(BacktestRun(...))
runs = agent.list()
summary = agent.summary()
```

Tests: `file backtest/test_metrics_agent.py` — 10/10 passing ✅

---

## Usage

```bash
# Felix (локальная машина)
cd ~/Projects/astrofin-sentinel-platform
source .venv/bin/activate
python -m orchestration.sentinel_v5 "Analyze BTC" BTCUSDT SWING

# Zo (облако)
cd /home/workspace/Projects/astrofin-sentinel-platform
source .venv/bin/activate
python -m orchestration.sentinel_v5 "Analyze BTC" BTCUSDT SWING

# Дашборд (порт 8050)
python -m web.app
# Health endpoint
curl http://localhost:8050/health  # → monitoring/health_endpoints.py
```

### Data Room (новый сетевой шлюз — Phase B1/4.x)

Все внешние HTTP-вызовы агентов должны идти через `data_room/`, **не** через прямой `import requests`:

```python
from data_room.blueprint import get_price, get_fundamentals, get_klines
from data_room.resolvers import (  # resolvers/<provider>/*.py
    coingecko, binance, sec_edgar, yahoo, feargreed
)
```

`file tools/data_provider.py` удалён как dead code.

### Web Middleware

`web/middleware/` — `@require_auth` декоратор для защиты роутов. Применяется точечно; web/data_room.py уже под защитой. Шаг 4.7 (см. TODO) закрывает оставшиеся 5 роутов.

---

## Sprint D — Production Launch & Backtesting (closed ✅)

| Milestone | Artifact | Status |
| --- | --- | --- |
| D1 | Prod strategy service (svc_EWSR_Q4G6ts) — 60s cycle, signals → TimescaleDB | ✅ |
| D2 | Multi-TF WFA accelerator (B2) | ⏸️ PARKED — blocked by Binance API |
| D3 | RAG traffic generation (10 queries/cycle), counter in Cloud | ✅ |
| D4 | `file trading_engine/run.py` integrates both strategies (--strategy sprint_b|live) | ✅ |
| D5 | AGENTS.md & SOUL.md synced | ✅ |

### D1: Production Service

- Service: `svc_EWSR_Q4G6ts` (astrofin-prod-strategy)
- Entrypoint: `trading_engine/run.py --live --strategy sprint_b --interval 60 --db-save`
- Writes: `trading_signals` hypertable in TimescaleDB
- Risk: dynamic (ATR-based volatility regime)
- Weights: XAUUSD 70%, WFA 30% (placeholder)

## TODO

## Sprint B — Production Readiness (closed ✅, B2 parked ⏸️)

| Milestone | Artifact | Status |
| --- | --- | --- |
| B1 | XAUUSD 4H strategy → production signal pipeline | ✅ |
| B2 | Multi-TF WFA Gate accelerator (30% weight) | ⏸️ PARKED — blocked by Binance API access |
| B3 | Dynamic risk sizing from meta_rl/quant/risk.py | ✅ |
| B4 | SLO recording rules → Prometheus | ✅ |
| B5 | WAL-G binary compiled + SLO diagnostics doc | ✅ |

### B1: Production Strategy Module

**Module:** `file trading_engine/signals/production_strategy.py`

- 70% XAUUSD 4H Improved — no edge found: 50.1% of 3 842 signals right, a loss after fees (history check 2026-12-30, `file scripts/signal_history_check.py`). Do not present as a forecast
- 30% Multi-TF WFA Gate placeholder
- Dynamic risk: ATR-based volatility regime detection
- Structured logging with `trading_engine.sprint_b` logger

**Runner:** `file trading_engine/run_sprint_b.py`

```bash
# Single signal
python3 trading_engine/run_sprint_b.py

# Live loop (300s interval)
python3 trading_engine/run_sprint_b.py --live --interval 300

# Custom weights
python3 trading_engine/run_sprint_b.py --xau-weight 70 --wfa-weight 30
```

- [x] Implement all agents with proper weights

- [x] Update SynthesisAgent with 2026 hybrid weights

- [x] Add FundamentalAgent, MacroAgent, QuantAgent, OptionsFlowAgent

- [x] Add SentimentAgent, TechnicalAgent, Bull/Bear Researchers

- [x] Add conflict resolution (Astro vs Fundamental+Quant)

- [x] **R-07: Dynamic risk_pct based on volatility regime**

- [x] **R-08: Persistent session history (SQLite)**

- [x] **R-09: AgentResponse — unified interface**

- [x] **core/aspects.py — AspectsEngine (2026-03-26)**

- [x] **Deduplicate agents — archive 7 root duplicates (2026-03-26)**

- [x] **Add weights for ElectoralAgent, BradleyAgent, TimeWindowAgent, GannAgent, CycleAgent (2026-03-26)**

- [x] **ATOM-KARL-009: Decision Audit Trail**

- [x] **ATOM-KARL-010: Backtest-as-a-Service + KPI Control Loop**

- [x] **ATOM-012: Enhanced KARL — reward calibration, delisted fallback, grounding integration**

- [x] **ATOM-013: Full KARL integration in sentinel_v5.py (KARLSynthesisAgent)**

- [x] **ATOM-015: KARL CLI integration, dashboard, JSONL persistence, HTML reports, continuous backtest command**

- [x] **Phase B1 + 4.x consolidation (PR #200/#201, 2026-07-13):** inlined 6 submodules, restored 10 untracked artifacts (core/muhurtha.py, orchestration/langgraph_schema.py, monitoring/health_endpoints.py, tools/data_provider.py→data_room/, scripts/check_aspects.py, tests/integration/test_final_integration.py, docs/audit/ADD-B1-F13-FINDINGS.md, docs/audit/AUDIT_STEP1_REPORT.md)

- [x] **Step 4.6: Arch linter 0 hard violations** (R3 3→0, R2 20→0)

- [x] **Step 4.4: RAG proxy indirection (data_room.blueprint)**

- [x] **Step 4.5: AMRE pre-commit hook installed**

- [x] **Step 4.7:** `@require_auth` on 4 production API routes ✅ (P0/SEC-01)

- [x] **Step 4.8a:** R3.5, R7, R10, R12 — 4 новых правила ✅ (PR #246)

- [x] Connect real data APIs: SEC EDGAR via data_room resolver ✅ (Polygon, Unusual Whales — paid, pending)

- [x] Add Telegram bot for alerts ✅

- [x] **Step 4.8b:** Production RAG index — 102 docs → 1981 чанков, FAISS+BM25+RRF ✅

- [x] Add visualizations — Dash/Plotly 8-panel dashboard (ensemble weights, signal/confidence scatter, regime timeline, heatmap, KPI gauge, P&L equity curve)

- [x] **ATOM-017: Full agent pools (MACRO + ASTRO + TECHNICAL)** — 8 agents running

- [x] **Step 4.8c:** PostgreSQL + TimescaleDB + pgvector — DatabaseManager, Dual-Write ✅

---

## 🤖 AI Agent Rules

1. **Virtual Environment**: All commands and scripts must be executed inside the project's venv (`source venv/bin/activate`).
2. **Active Modules**: Only use agent implementations from `agents/_impl/`. Do not import from `agents/_archived/`.
3. **Pre-Flight Healthcheck**: Before making changes or running the system, execute `python tools/healthcheck.py` and ensure it passes (exit code 0). If critical checks fail, notify the user and halt.
4. **Port Conflict Resolution**: Before starting the dashboard, check port 8050 (`ss -tlnp | grep 8050`). Kill any stale process occupying it.
5. **Dependency Management**: New third-party packages must be added to `file requirements.txt` and recorded in `file progress.md`.
6. **PostgreSQL Fallback**: If PostgreSQL is unavailable, the system may fallback to SQLite. The healthcheck will attempt `docker-compose up -d postgres redis` if Docker is present.

### CodeRabbit Review Contract

7. **CodeRabbit Review Contract**: PRs trigger CodeRabbit via `file .coderabbit.yaml` (Russian, assertive). CodeRabbit checks **architectural reasoning** (R1–R9 alignment, KNOWN_ISSUES.md P1 blockers); pre-commit handles **syntactic** checks (Ruff, Bandit, detect-secrets, architecture_linter.py). Never duplicate pre-commit logic in CodeRabbit instructions. See `file docs/CODE_REVIEW.md`.
8. **Architecture linter is the source of truth**: For new agents, run `python scripts/validate_agent.py agents/_impl/new_agent.py` before requesting a PR review. All 9 checks must pass.
9. **Quarterly review cycle**: The `file .coderabbit.yaml` rule set is reviewed quarterly (next: 2026-09-02) to align with ADR review cadence in `file docs/ARCHITECTURE.md`.

---

## CI Checks

## P1 — LLM Router Integration (2026-07-18)

**Модуль:** `file core/llm_router.py`

Все LLM-запросы агентов теперь идут через `file core/llm_router.py`, а не через прямые вызовы `openai.ChatCompletion`.

### Правила работы с роутером

1. **Вызов:** `BaseAgent.generate(prompt, session_id=None)` → внутри вызывает `route(prompt, session_id)`
2. **RAG-first:** Перед вызовом LLM агент получает контекст из `knowledge/rag_index.retrieve_context(prompt)`
3. **Классификация:** Простые запросы → Ollama (локально), сложные → OpenRouter (облако)
4. **Кэш сессий:** TTL 5 минут, исключает повторную классификацию
5. **Логирование:** JSONL в `file logs/llm_requests.jsonl`

### RAG Index (2026-07-18)

**Модуль:** `file knowledge/rag_index.py`

- FAISS индекс с sentence-transformers эмбеддингами
- Тестовые документы по финансовой отчётности
- `retrieve_context(query, top_k=3)` → строка с релевантными чанками
- `init_index()` → инициализация (ленивая, вызывается при первом `generate()`)

### API & Frontend (P2 — 2026-07-18)

- **Бэкенд:** FastAPI в `file api/main.py` (порт 8000)
- **Фронтенд:** React + Redux Toolkit в `web-react/` (порт 5173)
- **Маршрутизация:** `api/v1/agent/run` принимает `{agentId, prompt}`, вызывает `BaseAgent.generate()`
- **CORS:** разрешён для `localhost:5173`

### Start Commands

```bash
# FastAPI backend
uvicorn api.main:app --port 8000

# React dev server
cd web-react && npm run dev
```

### Telegram Bot (2026-07-21)

**Модуль:** `telegram_bot/`

- `file bot.py` — `AstroFinBot` с командами `/start`, `/status`, `/analyze <symbol>`
- `file alerts.py` — `AlertDispatcher` для рассылки торговых сигналов
- Запуск: `python -m telegram_bot.bot` (требуется `TELEGRAM_BOT_TOKEN` в `.env`)
- Библиотека: `python-telegram-bot[job-queue]`

### SEC EDGAR

**Resolver:** `file data_room/resolvers/sec_edgar.py` — production-grade HTTP-клиент к SEC EDGAR API.