# System Architecture

Visualisasi arsitektur Token ROI Analyzer.

## System Overview

```mermaid
graph TB
    subgraph "Data Source"
        API[Jupiter DataAPI]
        DB[(trending.db)]
    end

    subgraph "Analysis Layer"
        SQL[SQL Analysis Scripts]
        EXP[01_data_exploration]
        ROI[02_roi_calculation]
        PAT[03_pattern_discovery]
        OPT[04_formula_optimization]
    end

    subgraph "Application Layer"
        SCR[scorer.py]
        ALR[alert.py]
        BCK[backtest.py]
    end

    subgraph "Output"
        CON[Console Output]
        TG[Telegram Alerts]
        RPT[Backtest Reports]
    end

    API --> DB
    DB --> SQL
    SQL --> EXP --> ROI --> PAT --> OPT

    DB --> SCR --> CON
    DB --> ALR --> CON
    ALR --> TG
    DB --> BCK --> RPT
```

## Data Flow

```mermaid
sequenceDiagram
    participant API as Jupiter API
    participant DB as trending.db
    participant Scorer as scorer.py
    participant Alert as alert.py
    participant User as User/Telegram

    Note over API,DB: Data Collection (External)
    API->>DB: Fetch trending tokens
    DB->>DB: Store snapshots

    Note over DB,User: Analysis Flow
    User->>Scorer: python scorer.py --db trending.db
    Scorer->>DB: Query latest snapshots
    DB-->>Scorer: Token data
    Scorer->>Scorer: Apply scoring formula
    Scorer-->>User: Scored token list

    Note over DB,User: Alert Flow
    loop Every 5 minutes
        Alert->>DB: Query matching tokens
        DB-->>Alert: New signals
        Alert->>User: Console + Telegram alert
    end
```

## Component Details

### 1. Data Layer

```mermaid
erDiagram
    trending {
        int id PK
        int ts "Unix timestamp"
        text ca "Contract address"
        text symbol "Token symbol"
        real age_days "Token age"
        int holders "Holder count"
        real mcap "Market cap USD"
        real bundler_pct "Bundler percentage"
        real fresh_pct "Fresh wallet pct"
        real top10_holder_pct "Top 10 concentration"
        real bluechip_pct "Bluechip holder pct"
        real holder_change_1h "1h holder change"
        real price_change_24h "24h price change"
    }
```

### 2. Scoring System

```mermaid
flowchart LR
    subgraph "Input Parameters"
        M[mcap]
        A[age_days]
        B[bundler_pct]
        H[holders]
        T[top10_pct]
    end

    subgraph "Scoring Rules"
        S1[mcap < 8k = +25<br>mcap < 10k = +20]
        S2[age 2-5d = +20]
        S3[bundler < 10% = +20<br>bundler < 18% = +15]
        S4[holders 100-250 = +15]
        S5[top10 > 20% = +20]
    end

    subgraph "Grade"
        G[S: 80+<br>A: 65-79<br>B: 50-64<br>C: 35-49<br>D: <35]
    end

    M --> S1 --> G
    A --> S2 --> G
    B --> S3 --> G
    H --> S4 --> G
    T --> S5 --> G
```

### 3. Alert System

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Checking: Timer (5 min)
    Checking --> NewSignal: Token matches formula
    Checking --> Idle: No new tokens
    NewSignal --> Alerting: Not previously alerted
    NewSignal --> Idle: Already alerted
    Alerting --> SaveCache: Add to alerted set
    SaveCache --> SendConsole: Print alert
    SendConsole --> SendTelegram: If configured
    SendTelegram --> Idle
    SendConsole --> Idle: No Telegram
```

### 4. Backtest System

```mermaid
flowchart TB
    subgraph "Input"
        DB[(trending.db)]
        F[Formulas Config]
    end

    subgraph "Processing"
        E[Get All Entry Points]
        C[Calculate Forward ROI]
        M[Match Against Formulas]
        A[Aggregate Results]
    end

    subgraph "Output"
        R[Win Rate]
        ROI[Avg ROI]
        S[Signal Count]
    end

    DB --> E --> C --> M
    F --> M --> A
    A --> R
    A --> ROI
    A --> S
```

## Formula Tiers

```mermaid
graph LR
    subgraph "Tier S (66.7%)"
        S[mcap < 8k<br>age 2-5d<br>bundler < 18%<br>top10 > 15%]
    end

    subgraph "Tier A (66.7%)"
        A[mcap < 10k<br>age 2-5d<br>bundler < 18%<br>holders < 350<br>top10 > 20%]
    end

    subgraph "Tier B (58.3%)"
        B[mcap < 12k<br>age 2-5d<br>bundler < 18%<br>top10 > 15%]
    end

    subgraph "Tier C (40%)"
        C[mcap < 15k<br>age 2-6d<br>bundler < 18%]
    end

    S --> |"Higher quality<br>fewer signals"| A
    A --> |"Balance"| B
    B --> |"More signals<br>lower quality"| C
```

## File Structure

```
token-roi-analyzer/
├── README.md                 # Project overview
├── analysis/                 # SQL analysis scripts
│   ├── 01_data_exploration.sql
│   ├── 02_roi_calculation.sql
│   ├── 03_pattern_discovery.sql
│   └── 04_formula_optimization.sql
├── scripts/                  # Python tools
│   ├── scorer.py            # Token scorer
│   ├── alert.py             # Alert monitor
│   └── backtest.py          # Formula backtester
└── docs/                    # Documentation
    ├── METHODOLOGY.md       # Analysis methodology
    ├── ARCHITECTURE.md      # This file
    ├── API_REFERENCE.md     # Python API docs
    └── USER_GUIDE.md        # Usage tutorial
```

## Technology Stack

| Component | Technology |
|-----------|------------|
| Database | SQLite |
| Language | Python 3.8+ |
| Data Source | Jupiter DataAPI |
| Notifications | Telegram Bot API |
| Visualization | Mermaid diagrams |

## Dependencies

```
Python Standard Library:
- sqlite3
- argparse
- dataclasses
- typing
- json
- time
- os
- datetime
- collections

Optional:
- requests (for Telegram notifications)
```

## Performance Considerations

1. **Database Queries**
   - Uses indexed columns (ca, ts)
   - Aggregates with subqueries for latest snapshots
   - Forward-looking ROI calculated with correlated subquery

2. **Memory Usage**
   - Processes tokens one at a time for scoring
   - Caches alerted tokens in JSON file
   - Backtest loads all entries into memory (suitable for ~10k records)

3. **Scalability**
   - Current design suitable for ~100k records
   - For larger datasets, consider:
     - Database indexing optimization
     - Batch processing
     - Incremental backtest updates
