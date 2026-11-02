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
