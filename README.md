# Token ROI Analyzer

Analisis pattern untuk prediksi ROI token berdasarkan on-chain metrics.

## Results Summary

| Formula | Win Rate | Avg ROI | Signals |
|---------|----------|---------|---------|
| **Refined (Best)** | **66.7%** | +359% | 6 |
| Tier S | 66.7% | +250% | 6 |
| Tier B | 58.3% | +242% | 12 |
| Tier C | 40.0% | +147% | 30 |

## Best Formula (66.7% Win Rate)

```
mcap        < $10,000
age_days    2 - 5 days
bundler_pct < 18%
holders     < 350
top10_pct   > 20%
```

## Key Insights

| Parameter | Optimal | Why |
|-----------|---------|-----|
| **mcap** | < $10k | Early entry, max upside |
| **age** | 2-5 days | Survived dump, still early |
| **bundler** | < 18% | Low manipulation |
| **holders** | < 350 | Not overcrowded |
| **top10** | > 20% | Committed holders |

## Red Flags (Avoid)

| Parameter | Danger | Risk |
|-----------|--------|------|
| bundler > 30% | High | Manipulation |
| fresh > 10% | High | Sybil attack |
| top10 < 15% | Medium | No committed holders |
| holders > 500 | Medium | Late entry |

## Project Structure

```
token-roi-analyzer/
├── README.md
├── analysis/
│   ├── 01_data_exploration.sql
│   ├── 02_roi_calculation.sql
│   ├── 03_pattern_discovery.sql
│   └── 04_formula_optimization.sql
├── scripts/
│   ├── scorer.py          # Score tokens
│   ├── alert.py           # Alert for new signals
│   └── backtest.py        # Backtest formula
└── docs/
    └── METHODOLOGY.md
```

## Quick Start

### 1. Score Current Tokens

```bash
python scripts/scorer.py --db /path/to/trending.db
```

### 2. Run Alert Monitor

```bash
python scripts/alert.py --db /path/to/trending.db --interval 300
```

### 3. Backtest Formula

```bash
python scripts/backtest.py --db /path/to/trending.db
```

## Data Source

Data from Jupiter DataAPI trending endpoint:
```
GET https://datapi.jup.ag/v2/assets/toptrending/24h
```

## Methodology

See [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for detailed analysis process.

## Detected Winners (Sample)

| Token | Entry Mcap | ROI |
|-------|------------|-----|
| VOR | $8,909 | +928% |
| INU | $5,134 | +595% |
| Singularity | $4,429 | +396% |
| TRUTH | $7,682 | +235% |

## License

MIT
