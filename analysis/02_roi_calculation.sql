-- ============================================
-- 02_roi_calculation.sql
-- Calculate ROI for each token entry point
-- ============================================

-- Method 1: First seen vs Last seen ROI
-- This calculates ROI from first appearance to last appearance
WITH first_seen AS (
  SELECT ca, symbol, MIN(ts) as first_ts
  FROM trending
  GROUP BY ca
),
last_seen AS (
  SELECT ca, MAX(ts) as last_ts
  FROM trending
  GROUP BY ca
),
roi_first_last AS (
  SELECT
    f.ca,
    f.symbol,
    t1.mcap as first_mcap,
    t2.mcap as last_mcap,
    ROUND((t2.mcap - t1.mcap) / t1.mcap * 100, 2) as roi_pct,
    t1.bluechip_pct,
    t1.bundler_pct,
    t1.fresh_pct,
    t1.top10_holder_pct,
    t1.holders,
    t1.age_days
  FROM first_seen f
  JOIN last_seen l ON f.ca = l.ca
  JOIN trending t1 ON f.ca = t1.ca AND f.first_ts = t1.ts
  JOIN trending t2 ON l.ca = t2.ca AND l.last_ts = t2.ts
  WHERE t1.mcap > 0 AND t2.mcap > 0 AND t1.bluechip_pct IS NOT NULL
)
SELECT * FROM roi_first_last ORDER BY roi_pct DESC LIMIT 20;

-- Method 2: Each snapshot as entry point with MAX future mcap
-- This finds the best possible exit for each entry
WITH snapshots_with_future AS (
  SELECT
    t1.ca,
    t1.symbol,
    t1.ts as entry_ts,
    datetime(t1.ts, 'unixepoch') as entry_time,
    t1.mcap as entry_mcap,
    t1.holders,
    t1.age_days,
    t1.bundler_pct,
    t1.fresh_pct,
    t1.top10_holder_pct,
    t1.bot_degen_pct,
    t1.holder_change_1h,
    t1.holder_change_24h,
    t1.price_change_24h,
    (SELECT MAX(t2.mcap) FROM trending t2 WHERE t2.ca = t1.ca AND t2.ts > t1.ts) as max_future_mcap
  FROM trending t1
  WHERE t1.bluechip_pct IS NOT NULL AND t1.mcap > 0
),
roi_max_future AS (
  SELECT *,
    ROUND((max_future_mcap - entry_mcap) / entry_mcap * 100, 2) as max_roi
  FROM snapshots_with_future
  WHERE max_future_mcap IS NOT NULL
)
SELECT
  symbol,
  entry_time,
  ROUND(entry_mcap, 0) as mcap,
  holders,
  ROUND(age_days, 1) as age,
  ROUND(bundler_pct, 1) as bundler,
  ROUND(top10_holder_pct, 1) as top10,
  ROUND(max_roi, 1) as max_roi_pct
FROM roi_max_future
ORDER BY max_roi DESC
LIMIT 20;
