# API Reference

Complete API documentation for Token ROI Analyzer scripts.

---

## scorer.py

Token scoring based on the optimized ROI prediction formula.

### Classes

#### `TokenScore`

Dataclass representing a scored token.

```python
@dataclass
class TokenScore:
    ca: str           # Contract address
    symbol: str       # Token symbol
    mcap: float       # Market cap in USD
    holders: int      # Total holders
    age_days: float   # Token age in days
    bundler_pct: float # Bundler percentage
    top10_pct: float  # Top 10 holder concentration
    score: int        # Calculated score (0-100)
    grade: str        # Grade (S/A/B/C/D)
    signals: List[str] # Signal descriptions
```

#### `TokenScorer`

Main class for scoring tokens.

```python
class TokenScorer:
    THRESHOLDS = {
        'mcap_max': 10000,
        'age_min': 2,
        'age_max': 5,
        'bundler_max': 18,
        'holders_max': 350,
        'top10_min': 20,
    }
```

**Methods:**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `__init__` | `db_path: str` | `None` | Initialize with database path |
| `get_latest_snapshot` | - | `List[dict]` | Get latest snapshot of all tokens |
| `score_token` | `token: dict` | `TokenScore` | Score a single token |
| `matches_best_formula` | `token: dict` | `bool` | Check if token matches best formula |
| `score_all` | `min_grade: str = 'C'` | `List[TokenScore]` | Score all tokens with grade filter |
| `find_signals` | - | `List[TokenScore]` | Find tokens matching best formula |
| `close` | - | `None` | Close database connection |

### CLI Usage

```bash
# Basic usage - show all tokens grade C and above
python scorer.py --db /path/to/trending.db

# Show only grade A and above
python scorer.py --db /path/to/trending.db --min-grade A

# Show only signals matching best formula
python scorer.py --db /path/to/trending.db --signals-only
```

### CLI Arguments

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `--db` | string | Yes | - | Path to trending.db |
| `--min-grade` | choice | No | C | Minimum grade (S/A/B/C/D) |
| `--signals-only` | flag | No | False | Only show best formula matches |

### Scoring Algorithm

```python
def score_token(token):
    score = 0

    # Mcap scoring (max 25 points)
    if mcap < 8000:
        score += 25
    elif mcap < 10000:
        score += 20
    elif mcap < 15000:
        score += 10

    # Age scoring (max 20 points)
    if 2 <= age_days <= 5:
        score += 20
    elif age_days < 7:
        score += 10

    # Bundler scoring (max 20 points)
    if bundler_pct < 10:
        score += 20
    elif bundler_pct < 18:
        score += 15
    elif bundler_pct < 25:
        score += 5

    # Holders scoring (max 15 points)
    if 100 <= holders <= 250:
        score += 15
    elif holders < 350:
        score += 10

    # Top10 scoring (max 20 points)
    if top10_pct >= 20:
        score += 20
    elif top10_pct >= 15:
        score += 10

    return score  # Max possible: 100
```

---

## alert.py

Real-time monitoring for new token signals.

### Classes

#### `AlertMonitor`

Monitor for detecting and alerting new signals.

```python
class AlertMonitor:
    THRESHOLDS = {
        'mcap_max': 10000,
        'age_min': 2,
        'age_max': 5,
        'bundler_max': 18,
        'holders_max': 350,
        'top10_min': 20,
    }
```

**Methods:**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `__init__` | `db_path: str, telegram_token: str = None, telegram_chat_id: str = None` | `None` | Initialize monitor |
| `load_alerted_tokens` | - | `None` | Load cache from file |
| `save_alerted_tokens` | - | `None` | Save cache to file |
| `get_matching_tokens` | - | `List[dict]` | Query tokens matching formula |
| `format_alert` | `token: dict` | `str` | Format alert message |
| `send_telegram` | `message: str` | `None` | Send Telegram notification |
| `check_and_alert` | - | `List[dict]` | Check for new signals |
| `run_loop` | `interval: int = 300` | `None` | Run monitoring loop |

### CLI Usage

```bash
# Basic monitoring (check every 5 minutes)
python alert.py --db /path/to/trending.db

# Custom interval (check every 2 minutes)
python alert.py --db /path/to/trending.db --interval 120

# With Telegram notifications
python alert.py --db /path/to/trending.db \
    --telegram-token "YOUR_BOT_TOKEN" \
    --telegram-chat-id "YOUR_CHAT_ID"

# Check once and exit
python alert.py --db /path/to/trending.db --once
```

### CLI Arguments

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `--db` | string | Yes | - | Path to trending.db |
| `--interval` | int | No | 300 | Check interval in seconds |
| `--telegram-token` | string | No | None | Telegram bot token |
| `--telegram-chat-id` | string | No | None | Telegram chat ID |
| `--once` | flag | No | False | Check once and exit |

### Alert Message Format

```
NEW SIGNAL: {symbol}

CA: {contract_address}

Metrics:
  Mcap: ${mcap}
  Holders: {holders}
  Age: {age} days
  Bundler: {bundler}%
  Top10: {top10}%

Formula: 66.7% Win Rate
Time: {timestamp}

Links:
  DexScreener: https://dexscreener.com/solana/{ca}
  Birdeye: https://birdeye.so/token/{ca}
  Jupiter: https://jup.ag/swap/SOL-{ca}
```

### Cache File

Location: `~/.token_alerts_cache.json`

Format:
```json
{
    "alerted": ["ca1", "ca2", "ca3"]
}
```

---

## backtest.py

Backtest ROI prediction formulas against historical data.

### Classes

#### `BacktestResult`

Dataclass for backtest results.

```python
@dataclass
class BacktestResult:
    name: str           # Formula name
    total_signals: int  # Total matching entries
    winners: int        # Entries with >100% ROI
    win_rate: float     # Win percentage
    avg_roi: float      # Average ROI
    best_roi: float     # Best ROI achieved
    worst_roi: float    # Worst ROI achieved
```

#### `FormulaBacktester`

Backtest different formulas.

```python
class FormulaBacktester:
    FORMULAS = {
        'refined': {...},
        'tier_s': {...},
        'tier_b': {...},
        'tier_c': {...},
        'aggressive': {...},
        'conservative': {...},
    }
```

**Methods:**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `__init__` | `db_path: str` | `None` | Initialize with database |
| `get_all_entry_points` | - | `List[dict]` | Get all entries with forward ROI |
| `matches_formula` | `entry: dict, formula: dict` | `bool` | Check if entry matches formula |
| `backtest_formula` | `formula: dict, name: str, entries: List[dict]` | `BacktestResult` | Backtest single formula |
| `run_all_backtests` | - | `List[BacktestResult]` | Run all predefined backtests |
| `show_matching_tokens` | `formula_name: str` | `None` | Show tokens for formula |
| `close` | - | `None` | Close database connection |

### CLI Usage

```bash
# Run all backtests
python backtest.py --db /path/to/trending.db

# Show tokens for specific formula
python backtest.py --db /path/to/trending.db --show-tokens refined
```

### CLI Arguments

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `--db` | string | Yes | - | Path to trending.db |
| `--show-tokens` | string | No | None | Show tokens for formula name |

### Predefined Formulas

```python
FORMULAS = {
    'refined': {
        'mcap_max': 10000,
        'age_min': 2,
        'age_max': 5,
        'bundler_max': 18,
        'holders_max': 350,
        'top10_min': 20,
    },
    'tier_s': {
        'mcap_max': 8000,
        'age_min': 2,
        'age_max': 5,
        'bundler_max': 18,
        'top10_min': 15,
    },
    'tier_b': {
        'mcap_max': 12000,
        'age_min': 2,
        'age_max': 5,
        'bundler_max': 18,
        'top10_min': 15,
    },
    'tier_c': {
        'mcap_max': 15000,
        'age_min': 2,
        'age_max': 6,
        'bundler_max': 18,
    },
    'aggressive': {
        'mcap_max': 15000,
        'bundler_max': 20,
    },
    'conservative': {
        'mcap_max': 8000,
        'age_min': 2,
        'age_max': 4,
        'bundler_max': 12,
        'holders_max': 300,
        'top10_min': 22,
    },
}
```

### Formula Parameter Reference

| Parameter | Description | Type |
|-----------|-------------|------|
| `mcap_max` | Maximum market cap | float |
| `mcap_min` | Minimum market cap | float |
| `age_min` | Minimum age in days | float |
| `age_max` | Maximum age in days | float |
| `bundler_max` | Maximum bundler percentage | float |
| `bundler_min` | Minimum bundler percentage | float |
| `holders_max` | Maximum holder count | int |
| `holders_min` | Minimum holder count | int |
| `top10_min` | Minimum top 10 holder percentage | float |
| `top10_max` | Maximum top 10 holder percentage | float |
| `fresh_max` | Maximum fresh wallet percentage | float |
| `bot_degen_max` | Maximum bot/degen percentage | float |

---

## SQL Analysis Scripts

### 01_data_exploration.sql

Explore and understand the dataset.

```sql
-- Table structure
.schema trending

-- Basic stats
SELECT COUNT(*) as total,
       COUNT(DISTINCT ca) as unique_tokens
FROM trending;

-- Column distributions
SELECT metric, MIN(val), AVG(val), MAX(val)
FROM (SELECT 'bundler_pct' as metric, bundler_pct as val FROM trending)
GROUP BY metric;
```

### 02_roi_calculation.sql

Calculate ROI using different methods.

```sql
-- Method 1: First to Last ROI
-- Method 2: Max Future ROI (recommended)
```

### 03_pattern_discovery.sql

Discover patterns between winners and losers.

```sql
-- Compare WINNERS vs LOSERS
-- Analyze by ROI category
-- Key findings documented
```

### 04_formula_optimization.sql

Optimize formula for highest win rate.

```sql
-- Test different filter combinations
-- Find optimal thresholds
-- Validate with sample tokens
```
