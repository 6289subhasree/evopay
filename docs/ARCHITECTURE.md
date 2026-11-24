# EvoPay AI — Technical Architecture

This document details the architectural design, component interactions, risk scoring pipeline, and security boundaries of the EvoPay adaptive fraud defense platform.

---

## 1. High-Level Architecture Overview

EvoPay implements an adversarial **Red Team vs. Blue Team** continuous feedback loop hosted across Vercel (Frontend) and Google Cloud Run (Backend):

```mermaid
flowchart TB
    subgraph Client["Web App (Vercel)"]
        UI["React 19 + TypeScript SPA"]
        COP["Gemini AI Copilot UI"]
    end

    subgraph API_Gateway["Vercel Edge Proxy"]
        REV["Reverse Proxy: /api/* → Cloud Run"]
    end

    subgraph Backend["Core API (Google Cloud Run · Mumbai)"]
        AUTH["Session & Auth Controller (Argon2 + HttpOnly Cookie)"]
        RISK["Risk Evaluation Engine (4 Signals)"]
        RED["Red Team Attack Generator & Mutator"]
        ANALYST["Gemini Copilot Service"]
    end

    subgraph Data["Persistence & Models"]
        DB[("Database (SQLite / PostgreSQL)")]
        ML["ML Pipeline (HistGradientBoosting + Isolation Forest)"]
        SEC["Google Secret Manager (GEMINI_API_KEY)"]
    end

    UI --> REV --> AUTH
    AUTH --> RISK & RED
    RISK --> ML
    RISK & RED --> DB
    COP --> REV --> ANALYST
    ANALYST --> SEC
```

---

## 2. Risk Evaluation Pipeline

Every inbound payment transaction is processed through four parallel signal extractors:

```mermaid
flowchart LR
    TX[Incoming Transaction] --> S1 & S2 & S3 & S4
    
    subgraph Signals["Signal Scoring Engine"]
        S1["ML Classifier (35%)<br/>HistGradientBoosting"]
        S2["Graph Intelligence (25%)<br/>Shared Device & Entity Links"]
        S3["Anomaly Detection (20%)<br/>Isolation Forest"]
        S4["Behavioral Baseline (20%)<br/>Velocity & Deviation"]
    end

    S1 & S2 & S3 & S4 --> AGG["Score Aggregator (0–100)"]
    AGG --> DEC{"Policy Decision Matrix"}
    DEC -->|0–30| ALLOW[ALLOW: Pass Through]
    DEC -->|31–60| VERIFY[VERIFY: OTP Step-Up]
    DEC -->|61–80| HOLD[HOLD: Analyst Review Queue]
    DEC -->|81–100| BLOCK[BLOCK: Incident Auto-Created]
```

---

## 3. Red Team Adversarial Evolution

The platform does not rely solely on static historical datasets. The Red Team engine generates synthetic attack variations across 10 distinct fraud vectors (card testing, credential stuffing, mule account laundering, velocity surges) and tracks evasion:

1. **Attack Generation**: Injects mutated parameters (changing IPs, spoofed fingerprints, transaction jitter).
2. **Defensive Evaluation**: Scores against the active Blue Team model ensemble.
3. **Blind Spot Detection**: If evasion occurs, the parameters are registered as an uncontained incident.
4. **Adaptive Feedback**: Generates retraining candidates and rule adjustments to harden future iterations.

---

## 4. Security & Isolation Boundaries

- **Authentication**: Passwords hashed using Argon2id with random salt.
- **Session Security**: Server-side session store with `HttpOnly`, `SameSite=Lax`, and `Secure` cookie attributes.
- **Workspace Isolation**: Multi-tenant database records isolated by user workspace ID.
- **CSRF Protection**: Token validation on all non-safe HTTP methods (POST, PUT, DELETE).
- **Secrets Management**: API credentials and signing keys sourced exclusively through runtime environment variables or Google Secret Manager.

---

## 5. Subsystem Interfaces & Core Service Contracts

The platform components communicate through explicit internal contracts:

| Subsystem Module | Primary Service Class / Function | Key Input Contract | Output / Side Effect |
|---|---|---|---|
| `backend/services/risk_engine.py` | `evaluate_transaction_risk()` | Inbound transaction dict (amount, customer, merchant, device, location) | `RiskAnalysisResponse` (score 0–100, signal breakdowns, decision reasons) |
| `backend/ml/predict.py` | `predict()` | Featurized 17-element numeric vector | ML fraud probability (`float` 0.0–1.0) via `HistGradientBoostingClassifier` |
| `backend/services/attack_engine.py` | `generate_attack()`, `evolve_attack()` | Strategy name, generation count, parent attack ID | Mutated synthetic transactions, updated evasion score, incident record |
| `backend/services/analyst.py` | `router.post("/chat")` | Natural language question + live transaction context | Grounded investigation brief / root-cause summary via Google Gemini |
| `backend/services/investigator.py` | `investigate_transaction()` | Transaction ID, entity relationships | `InvestigatorResponse` (verdict, evidence list, recommended mitigations) |
| `backend/database.py` | `get_connection()` | SQLite / PostgreSQL connection parameters | Thread-safe database connection context manager |

---

## 6. End-to-End Evaluation Data Flow

```mermaid
sequenceDiagram
    autonumber
    actor Client as Web App / UPI Terminal
    participant Gateway as Vercel Edge Proxy
    participant Auth as Auth & Session Gate
    participant Risk as Risk Scoring Engine
    participant ML as ML & Graph Models
    participant DB as Relational Store (SQLite/PG)
    participant Analyst as Gemini Copilot

    Client->>Gateway: POST /api/transactions/{id}/analyze
    Gateway->>Auth: Forward with Session Cookie & CSRF Token
    Auth->>Auth: Validate Argon2 Session & Workspace Scope
    Auth->>Risk: Dispatch Transaction Payload
    par Parallel Signal Extraction
        Risk->>ML: HistGradientBoosting ML Score (35%)
        Risk->>ML: Shared Device & Entity Graph (25%)
        Risk->>ML: Isolation Forest Anomaly (20%)
        Risk->>Risk: Velocity & Deviation Baseline (20%)
    end
    Risk->>Risk: Aggregate Weighted Score (0–100) & Classify
    opt Threshold Exceeded (Score >= 81)
        Risk->>DB: Auto-create Uncontained Incident
    end
    Risk->>DB: Persist Scored Transaction & Audit Event
    Risk-->>Client: Return RiskAnalysisResponse
    opt Analyst Explanatory Query
        Client->>Analyst: POST /api/analyst/chat (Context + Query)
        Analyst-->>Client: Grounded Plain-English Root Cause Brief
    end
```

---

## 7. Runtime Configuration & Environment Matrix

| Variable | Scope | Default | Description |
|---|---|---|---|
| `DATABASE_URL` | Backend | `sqlite:///./evopay.db` | SQLAlchemy connection URI (supports SQLite & Cloud SQL PostgreSQL) |
| `EVOPAY_DATABASE_PATH` | Backend | `./evopay.db` | Raw filesystem path for direct SQLite operations |
| `GEMINI_API_KEY` | Backend | *(empty)* | Google AI Studio API key injected via Secret Manager |
| `GEMINI_MODEL` | Backend | `gemini-3.5-flash-lite` | Active Gemini model variant for copilot explanations |
| `CORS_ORIGINS` | Backend | `http://localhost:5173,...` | Allowed CORS origins for web application clients |
| `PORT` | Backend | `8000` | HTTP port for Uvicorn process |
| `EVOPAY_ENV` | Backend | `development` | Runtime environment mode (`development`, `staging`, `production`) |
| `EVOPAY_SESSION_HOURS` | Backend | `12` | Session lifetime before re-authentication is required |
| `VITE_API_URL` | Frontend | `http://127.0.0.1:8000/api` | Target API gateway address for frontend AJAX queries |
