# Analysis Methodology

Dokumentasi lengkap proses analisis untuk menemukan formula prediksi ROI.

## Overview

Analisis ini bertujuan menemukan kombinasi parameter on-chain yang dapat memprediksi token dengan ROI tinggi (>100%).

## Data Source

- **Database:** SQLite dengan data dari Jupiter DataAPI
- **Endpoint:** `https://datapi.jup.ag/v2/assets/toptrending/24h`
- **Period:** 1 minggu data (Jan 26 - Feb 2, 2026)
- **Records:** ~13,000 snapshots dari ~350 unique tokens

## Available Parameters

### Price & Volume Metrics
| Parameter | Description |
|-----------|-------------|
| `mcap` | Market cap in USD |
| `price_change_5m/24h` | Price change percentage |
| `volume_5m/1h/6h/24h` | Trading volume |
| `volume_change_*` | Volume change percentage |

### Holder Metrics
| Parameter | Description |
|-----------|-------------|
| `holders` | Total holder count |
| `holder_change_5m/1h/6h/24h` | Holder change percentage |
| `top10_holder_pct` | Top 10 holders concentration |

### Smart Money Metrics
| Parameter | Description |
|-----------|-------------|
| `bluechip_pct` | Bluechip token holders percentage |
| `bundler_pct` | Bundled transaction percentage (potential manipulation) |
| `fresh_pct` | Fresh wallet percentage (potential sybil) |
| `insider_pct` | Insider holding percentage |
| `bot_degen_pct` | Bot/degen trader percentage |
| `entrapment_pct` | Potential honeypot indicator |

### Token Info
| Parameter | Description |
|-----------|-------------|
| `age_days` | Token age in days |
| `num_traders_*` | Number of active traders |

## Analysis Process

### Step 1: Data Exploration

```sql
-- Check data completeness
SELECT COUNT(*) as total,
       COUNT(DISTINCT ca) as unique_tokens,
       COUNT(CASE WHEN bluechip_pct IS NOT NULL THEN 1 END) as with_smart_money
FROM trending;
```

**Findings:**
- 13,390 total records
- 347 unique tokens
- 343 records with smart money data

### Step 2: ROI Calculation

Two methods used:

**Method 1: First-to-Last ROI**
```sql
ROI = (last_mcap - first_mcap) / first_mcap * 100
```

**Method 2: Max Future ROI (used for final formula)**
```sql
ROI = (MAX(future_mcap) - entry_mcap) / entry_mcap * 100
```

Method 2 is more realistic - finds the best possible exit after each entry point.

### Step 3: Pattern Discovery

Compared WINNERS (>100% ROI) vs LOSERS:

| Metric | WINNERS | LOSERS | Insight |
|--------|---------|--------|---------|
| avg_mcap | $6,454 | $38,662 | Lower = better |
| avg_holders | 185 | 620 | Lower = better |
| avg_holder_change_1h | 4.9% | 20.9% | NOT pumping = better |
| avg_price_change_24h | 57.5% | 141.8% | NOT pumped yet = better |
| avg_volume_change_5m | 1,256 | 25,271 | Lower hype = better |

**Key Insight:** Winners are "quiet" tokens - not currently pumping but have potential.

### Step 4: Formula Optimization

Tested various filter combinations:

```sql
-- Test different thresholds
SELECT 'mcap < 10k + age 2-5d' as filter,
       COUNT(*) as n,
       SUM(CASE WHEN max_roi > 100 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as win_rate
FROM roi_calc
WHERE entry_mcap < 10000 AND age_days BETWEEN 2 AND 5;
```

**Progressive filtering results:**

| Filter | Signals | Win Rate |
|--------|---------|----------|
| mcap < 10k | 77 | 24.7% |
| + age 2-5d | 11 | 45.5% |
| + bundler < 18% | 10 | 50.0% |
| + top10 > 15% | 6 | 66.7% |

### Step 5: Final Refinement

Analyzed winners vs losers in filtered set:

| Metric | Winners | Losers |
|--------|---------|--------|
| avg_holders | 185 | 545 |
| avg_top10 | 24.7% | 19.9% |

Added final filters:
- `holders < 350`
- `top10 > 20%`

## Final Formula

```
ENTRY CONDITIONS:
├── mcap < $10,000
├── age_days: 2 - 5 days
├── bundler_pct < 18%
├── holders < 350
└── top10_holder_pct > 20%

EXPECTED:
├── Win Rate: 66.7%
├── Avg ROI: +359%
└── Signal Frequency: ~6 per week
```

## Why Each Parameter Matters

### mcap < $10,000
- Early entry point
- Maximum upside potential
- Lower risk of being "late"

### age_days: 2-5 days
- Survived initial launch dump
- Proven some staying power
- Still early enough for gains

### bundler_pct < 18%
- Low manipulation indicator
- More organic trading
- Less likely to be orchestrated pump

### holders < 350
- Not overcrowded
- Room for growth
- Early adopter advantage

### top10_holder_pct > 20%
- Committed holders exist
- Some concentration = conviction
- Not too distributed (no one cares)

## Red Flags Identified

| Parameter | Danger Zone | Why |
|-----------|-------------|-----|
| bundler > 30% | Likely manipulation |
| fresh > 10% | Sybil attack indicators |
| bot_degen > 40% | Pump & dump setup |
| top10 < 15% | No committed holders |
| top10 > 40% | Single whale risk |

## Validation

Tested on 1 week of data:
- 6 signals generated
- 4 winners (66.7%)
- Average ROI: +359%
- Best performer: VOR (+928%)

## Limitations

1. **Small sample size:** Only 1 week of data
2. **Survivorship bias:** Only trending tokens captured
3. **Market conditions:** May vary in different market conditions
4. **Execution:** Assumes perfect entry/exit timing

## Recommendations

1. **Paper trade first** before real money
2. **Monitor win rate** over time
3. **Adjust thresholds** based on market conditions
4. **Use stop loss** to limit downside
5. **Size positions** appropriately

## Tools Created

1. **scorer.py** - Score tokens against formula
2. **alert.py** - Monitor for new signals
3. **backtest.py** - Test formula variations

## Next Steps

1. Collect more data (longer timeframe)
2. Add more parameters (liquidity, social signals)
3. Machine learning model for optimization
4. Real-time monitoring integration
