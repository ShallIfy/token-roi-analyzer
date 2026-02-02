# User Guide

Step-by-step tutorial untuk menggunakan Token ROI Analyzer.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Scoring Tokens](#scoring-tokens)
5. [Setting Up Alerts](#setting-up-alerts)
6. [Backtesting Formulas](#backtesting-formulas)
7. [Understanding the Formula](#understanding-the-formula)
8. [Telegram Integration](#telegram-integration)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- Python 3.8 or higher
- SQLite database with trending token data
- (Optional) Telegram bot for notifications

### Data Requirements

Your `trending.db` must have a `trending` table with these columns:
- `ca` - Contract address
- `symbol` - Token symbol
- `mcap` - Market cap in USD
- `holders` - Holder count
- `age_days` - Token age in days
- `bundler_pct` - Bundler percentage
- `top10_holder_pct` - Top 10 holder concentration
- `bluechip_pct` - Bluechip holder percentage (for filtering)

---

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/ShallIfy/token-roi-analyzer.git
cd token-roi-analyzer
```

### 2. Verify Python Version

```bash
python --version  # Should be 3.8+
```

### 3. (Optional) Install requests for Telegram

```bash
pip install requests
```

---

## Quick Start

### Score Current Tokens

```bash
python scripts/scorer.py --db /path/to/trending.db
```

Output:
```
============================================================
TOKEN SCORES (Grade >= C)
============================================================

[A] VOR (Score: 75)
    CA: DLn2VxzUq6uNdjF61kc86qSYtausjY8MZ85pM1Hwpump
    Mcap: $8,909 | Holders: 338 | Age: 2.8d
    Bundler: 1.2% | Top10: 30.7%
    Signals:
      - mcap $8909 < $10k (good)
      - age 2.8d in sweet spot (2-5d)
      - bundler 1.2% very low (excellent)
      - holders 338 < 350 (good)
      - top10 30.7% > 20% (committed holders)

============================================================
Total: 15 tokens
```

### Find Best Signals Only

```bash
python scripts/scorer.py --db /path/to/trending.db --signals-only
```

---

## Scoring Tokens

### Understanding Grades

| Grade | Score Range | Win Rate | Recommendation |
|-------|-------------|----------|----------------|
| S | 80-100 | ~70% | Strong buy signal |
| A | 65-79 | ~66% | Good opportunity |
| B | 50-64 | ~50% | Moderate potential |
| C | 35-49 | ~30% | Risky |
| D | 0-34 | <20% | Avoid |

### Scoring Breakdown

Each parameter contributes to the total score:

| Parameter | Max Points | Criteria |
|-----------|------------|----------|
| Market Cap | 25 | <$8k = 25, <$10k = 20, <$15k = 10 |
| Age | 20 | 2-5 days = 20, <7 days = 10 |
| Bundler | 20 | <10% = 20, <18% = 15, <25% = 5 |
| Holders | 15 | 100-250 = 15, <350 = 10 |
| Top 10 | 20 | >20% = 20, >15% = 10 |

### Filter by Grade

```bash
# Only show S and A grade tokens
python scripts/scorer.py --db trending.db --min-grade A

# Only show S grade tokens
python scripts/scorer.py --db trending.db --min-grade S
```

---

## Setting Up Alerts

### Basic Alert Monitoring

Run continuous monitoring:

```bash
python scripts/alert.py --db /path/to/trending.db
```

Output:
```
Starting alert monitor...
Database: /path/to/trending.db
Check interval: 300 seconds
Formula: mcap<$10k, age 2-5d, bundler<18%, holders<350, top10>20%
Expected win rate: 66.7%

Waiting for signals...

[14:30:45] No new signals
```

### Custom Check Interval

```bash
# Check every 2 minutes
python scripts/alert.py --db trending.db --interval 120

# Check every 10 minutes
python scripts/alert.py --db trending.db --interval 600
```

### One-Time Check

```bash
python scripts/alert.py --db trending.db --once
```

### Running in Background

```bash
# Using nohup
nohup python scripts/alert.py --db trending.db > alerts.log 2>&1 &

# Using screen
screen -S alerts
python scripts/alert.py --db trending.db
# Press Ctrl+A, D to detach

# Using pm2
pm2 start scripts/alert.py --name token-alerts -- --db trending.db
```

---

## Backtesting Formulas

### Run All Backtests

```bash
python scripts/backtest.py --db /path/to/trending.db
```

Output:
```
======================================================================
BACKTEST RESULTS
======================================================================
Formula          Signals  Winners   Win Rate    Avg ROI
----------------------------------------------------------------------
refined               6        4      66.7%     359.1%
tier_s                6        4      66.7%     250.0%
tier_b               12        7      58.3%     242.0%
tier_c               30       12      40.0%     147.0%
aggressive           50       15      30.0%      98.5%
conservative          3        2      66.7%     180.0%
----------------------------------------------------------------------
```

### Show Matching Tokens

```bash
python scripts/backtest.py --db trending.db --show-tokens refined
```

Output:
```
Tokens matching 'refined' formula:
--------------------------------------------------------------------------------
VOR          | mcap: $   8,909 | ROI:   928.5% | WIN
INU          | mcap: $   5,134 | ROI:   595.2% | WIN
Singularity  | mcap: $   4,429 | ROI:   396.2% | WIN
TRUTH        | mcap: $   7,682 | ROI:   235.5% | WIN
Israeli      | mcap: $   5,246 | ROI:     0.0% | LOSS
Elon         | mcap: $   7,589 | ROI:     0.0% | LOSS
--------------------------------------------------------------------------------
Total: 6 entries
```

---

## Understanding the Formula

### Best Formula (66.7% Win Rate)

```
Entry Conditions:
├── mcap        < $10,000
├── age_days    2 - 5 days
├── bundler_pct < 18%
├── holders     < 350
└── top10_pct   > 20%
```

### Why Each Parameter?

| Parameter | Threshold | Reasoning |
|-----------|-----------|-----------|
| **mcap < $10k** | Early entry | Maximum upside potential |
| **age 2-5 days** | Proven survivor | Passed initial dump phase |
| **bundler < 18%** | Low manipulation | Organic trading activity |
| **holders < 350** | Not crowded | Room for growth |
| **top10 > 20%** | Committed holders | Someone believes in it |

### Red Flags to Avoid

| Parameter | Danger Zone | Risk |
|-----------|-------------|------|
| bundler > 30% | High | Coordinated manipulation |
| fresh > 10% | High | Sybil/bot attack |
| bot_degen > 40% | High | Pump & dump |
| top10 < 15% | Medium | No committed holders |
| top10 > 40% | Medium | Single whale risk |

---

## Telegram Integration

### 1. Create Telegram Bot

1. Open Telegram and search for `@BotFather`
2. Send `/newbot`
3. Follow instructions to create bot
4. Save the bot token (format: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Get Chat ID

1. Start a chat with your new bot
2. Send any message
3. Visit: `https://api.telegram.org/bot<TOKEN>/getUpdates`
4. Find `"chat":{"id":123456789}` - that's your chat ID

### 3. Run with Telegram

```bash
python scripts/alert.py --db trending.db \
    --telegram-token "123456789:ABCdefGHIjklMNOpqrsTUVwxyz" \
    --telegram-chat-id "123456789"
```

### 4. Alert Message Example

```
NEW SIGNAL: VOR

CA: DLn2VxzUq6uNdjF61kc86qSYtausjY8MZ85pM1Hwpump

Metrics:
  Mcap: $8,909
  Holders: 338
  Age: 2.8 days
  Bundler: 1.2%
  Top10: 30.7%

Formula: 66.7% Win Rate
Time: 2026-02-02 14:30:45

Links:
  DexScreener: https://dexscreener.com/solana/DLn2...
  Birdeye: https://birdeye.so/token/DLn2...
  Jupiter: https://jup.ag/swap/SOL-DLn2...
```

---

## Troubleshooting

### Database Not Found

```
Error: unable to open database file
```

**Solution:** Check path to trending.db
```bash
ls -la /path/to/trending.db
```

### No Tokens Found

```
No tokens match the criteria.
```

**Solution:** Check if database has data with smart money metrics
```bash
sqlite3 trending.db "SELECT COUNT(*) FROM trending WHERE bluechip_pct IS NOT NULL;"
```

### Telegram Not Working

```
Telegram error: Connection refused
```

**Solutions:**
1. Verify bot token is correct
2. Verify chat ID is correct
3. Install requests: `pip install requests`
4. Check internet connection

### Cache Issues

If alerts repeat:
```bash
rm ~/.token_alerts_cache.json
```

### Permission Denied

```
PermissionError: [Errno 13] Permission denied
```

**Solution:**
```bash
chmod +x scripts/*.py
```

---

## Best Practices

1. **Paper Trade First**
   - Track signals without real money
   - Verify win rate matches expectations

2. **Position Sizing**
   - Never bet more than you can lose
   - Consider 1-2% per trade maximum

3. **Stop Loss**
   - Set mental or actual stop loss
   - Cut losers early

4. **Monitor Performance**
   - Track your actual results
   - Adjust thresholds if needed

5. **Market Conditions**
   - Formula tested on 1 week of data
   - May need adjustment for different markets
