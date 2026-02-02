# Quick Reference Card

Cheatsheet untuk Token ROI Analyzer.

---

## Commands

### scorer.py

```bash
# All tokens grade C+
python scripts/scorer.py --db trending.db

# Only grade A+
python scripts/scorer.py --db trending.db --min-grade A

# Only best formula matches
python scripts/scorer.py --db trending.db --signals-only
```

### alert.py

```bash
# Start monitoring (5 min interval)
python scripts/alert.py --db trending.db

# Custom interval (2 min)
python scripts/alert.py --db trending.db --interval 120

# With Telegram
python scripts/alert.py --db trending.db \
    --telegram-token "TOKEN" \
    --telegram-chat-id "CHAT_ID"

# Check once
python scripts/alert.py --db trending.db --once
```

### backtest.py

```bash
# Run all backtests
python scripts/backtest.py --db trending.db

# Show tokens for formula
python scripts/backtest.py --db trending.db --show-tokens refined
```

---

## Best Formula (66.7% Win Rate)

```
mcap        < $10,000
age         2 - 5 days
bundler     < 18%
holders     < 350
top10       > 20%
```

---

## Scoring Breakdown

| Parameter | Max Pts | Excellent | Good | OK |
|-----------|---------|-----------|------|-----|
| mcap | 25 | <$8k | <$10k | <$15k |
| age | 20 | 2-5d | <7d | - |
| bundler | 20 | <10% | <18% | <25% |
| holders | 15 | 100-250 | <350 | - |
| top10 | 20 | >20% | >15% | - |

---

## Grade Scale

| Grade | Score | Win Rate | Action |
|-------|-------|----------|--------|
| S | 80+ | ~70% | Strong signal |
| A | 65-79 | ~66% | Good signal |
| B | 50-64 | ~50% | Moderate |
| C | 35-49 | ~30% | Risky |
| D | <35 | <20% | Avoid |

---

## Red Flags

| Parameter | Danger | Risk Level |
|-----------|--------|------------|
| bundler > 30% | Manipulation | HIGH |
| fresh > 10% | Sybil | HIGH |
| bot_degen > 40% | Pump & dump | HIGH |
| top10 < 15% | No conviction | MEDIUM |
| top10 > 40% | Whale risk | MEDIUM |

---

## Formula Tiers

| Tier | Win Rate | Signals | Focus |
|------|----------|---------|-------|
| Refined | 66.7% | Low | Quality |
| Tier S | 66.7% | Low | Quality |
| Tier B | 58.3% | Medium | Balance |
| Tier C | 40.0% | High | Volume |

---

## File Locations

| File | Purpose |
|------|---------|
| `scripts/scorer.py` | Score tokens |
| `scripts/alert.py` | Monitor signals |
| `scripts/backtest.py` | Test formulas |
| `~/.token_alerts_cache.json` | Alert cache |

---

## SQL Quick Queries

```sql
-- Latest matching tokens
SELECT symbol, mcap, holders, bundler_pct, top10_holder_pct
FROM trending t1
WHERE ts = (SELECT MAX(ts) FROM trending t2 WHERE t2.ca = t1.ca)
  AND mcap < 10000
  AND age_days BETWEEN 2 AND 5
  AND bundler_pct < 18
  AND holders < 350
  AND top10_holder_pct > 20
  AND bluechip_pct IS NOT NULL;

-- Token count
SELECT COUNT(DISTINCT ca) FROM trending;

-- Date range
SELECT
  MIN(datetime(ts, 'unixepoch')) as start,
  MAX(datetime(ts, 'unixepoch')) as end
FROM trending;
```

---

## Telegram Setup

1. Create bot: Talk to `@BotFather`, send `/newbot`
2. Get token: `123456789:ABCdef...`
3. Get chat ID: `https://api.telegram.org/bot<TOKEN>/getUpdates`
4. Run: `--telegram-token "TOKEN" --telegram-chat-id "ID"`

---

## Background Running

```bash
# nohup
nohup python scripts/alert.py --db trending.db > alerts.log 2>&1 &

# screen
screen -S alerts
python scripts/alert.py --db trending.db
# Ctrl+A, D to detach

# pm2
pm2 start scripts/alert.py --name alerts -- --db trending.db
```

---

## Troubleshooting

| Error | Fix |
|-------|-----|
| Database not found | Check path |
| No tokens found | Check `bluechip_pct IS NOT NULL` |
| Telegram error | Check token & chat ID |
| Repeated alerts | `rm ~/.token_alerts_cache.json` |
| Permission denied | `chmod +x scripts/*.py` |
