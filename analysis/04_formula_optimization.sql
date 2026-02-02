-- ============================================
-- 04_formula_optimization.sql
-- Optimize formula for highest win rate
-- ============================================

-- Using forward-looking ROI (max future mcap after entry)
WITH snapshots_with_future AS (
  SELECT
    t1.ca, t1.symbol, t1.ts as entry_ts,
    t1.mcap as entry_mcap,
    t1.holders, t1.age_days,
    t1.bundler_pct, t1.top10_holder_pct,
    (SELECT MAX(t2.mcap) FROM trending t2 WHERE t2.ca = t1.ca AND t2.ts > t1.ts) as max_future_mcap
  FROM trending t1
  WHERE t1.bluechip_pct IS NOT NULL AND t1.mcap > 0
),
roi_calc AS (
  SELECT *,
    ROUND((max_future_mcap - entry_mcap) / entry_mcap * 100, 2) as max_roi
  FROM snapshots_with_future
  WHERE max_future_mcap IS NOT NULL
)

-- Test different filter combinations
SELECT 'mcap < 10k + age 2-5d' as filter,
  COUNT(*) as n,
  ROUND(SUM(CASE WHEN max_roi > 100 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) as win_rate
FROM roi_calc WHERE entry_mcap < 10000 AND age_days BETWEEN 2 AND 5

UNION ALL
SELECT 'mcap < 10k + age 2-5d + bundler < 18%',
  COUNT(*), ROUND(SUM(CASE WHEN max_roi > 100 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1)
FROM roi_calc WHERE entry_mcap < 10000 AND age_days BETWEEN 2 AND 5 AND bundler_pct < 18

UNION ALL
SELECT 'mcap < 8k + age 2-5d + bundler < 18%',
  COUNT(*), ROUND(SUM(CASE WHEN max_roi > 100 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1)
FROM roi_calc WHERE entry_mcap < 8000 AND age_days BETWEEN 2 AND 5 AND bundler_pct < 18

UNION ALL
SELECT 'mcap < 8k + age 2-5d + bundler < 18% + top10 > 15%',
  COUNT(*), ROUND(SUM(CASE WHEN max_roi > 100 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1)
FROM roi_calc WHERE entry_mcap < 8000 AND age_days BETWEEN 2 AND 5 AND bundler_pct < 18 AND top10_holder_pct > 15

UNION ALL
SELECT 'REFINED: mcap < 10k + age 2-5d + bundler < 18% + holders < 350 + top10 > 20%',
  COUNT(*), ROUND(SUM(CASE WHEN max_roi > 100 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1)
FROM roi_calc
WHERE entry_mcap < 10000
  AND age_days BETWEEN 2 AND 5
  AND bundler_pct < 18
  AND holders < 350
  AND top10_holder_pct > 20;

-- ============================================
-- FINAL BEST FORMULA (66.7% Win Rate)
-- ============================================
--
-- Entry Conditions:
--   mcap        < $10,000
--   age_days    BETWEEN 2 AND 5
--   bundler_pct < 18%
--   holders     < 350
--   top10_pct   > 20%
--
-- ============================================

-- Show tokens matching the best formula
WITH snapshots_with_future AS (
  SELECT
    t1.ca, t1.symbol,
    datetime(t1.ts, 'unixepoch', '+7 hours') as entry_time,
    t1.mcap as entry_mcap,
    t1.holders, t1.age_days,
    t1.bundler_pct, t1.top10_holder_pct,
    (SELECT MAX(t2.mcap) FROM trending t2 WHERE t2.ca = t1.ca AND t2.ts > t1.ts) as max_future_mcap
  FROM trending t1
  WHERE t1.bluechip_pct IS NOT NULL AND t1.mcap > 0
),
roi_calc AS (
  SELECT *,
    ROUND((max_future_mcap - entry_mcap) / entry_mcap * 100, 2) as max_roi
  FROM snapshots_with_future
  WHERE max_future_mcap IS NOT NULL
)
SELECT
  symbol,
  ca,
  entry_time,
  ROUND(entry_mcap, 0) as mcap,
  holders,
  ROUND(bundler_pct, 1) as bundler,
  ROUND(top10_holder_pct, 1) as top10,
  ROUND(max_roi, 1) as roi_pct,
  CASE WHEN max_roi > 100 THEN 'WIN' ELSE 'LOSS' END as result
FROM roi_calc
WHERE entry_mcap < 10000
  AND age_days BETWEEN 2 AND 5
  AND bundler_pct < 18
  AND holders < 350
  AND top10_holder_pct > 20
ORDER BY max_roi DESC;
