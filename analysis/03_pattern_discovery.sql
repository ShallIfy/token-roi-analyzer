-- ============================================
-- 03_pattern_discovery.sql
-- Discover patterns that predict high ROI
-- ============================================

-- Compare WINNERS (>100% ROI) vs LOSERS
WITH first_seen AS (
  SELECT ca, symbol, MIN(ts) as first_ts FROM trending GROUP BY ca
),
last_seen AS (
  SELECT ca, MAX(ts) as last_ts FROM trending GROUP BY ca
),
roi_calc AS (
  SELECT
    f.ca, f.symbol,
    ROUND((t2.mcap - t1.mcap) / t1.mcap * 100, 2) as roi_pct,
    t1.bluechip_pct, t1.bundler_pct, t1.fresh_pct,
    t1.bot_degen_pct, t1.top10_holder_pct,
    t1.holders, t1.mcap, t1.age_days,
    t1.holder_change_1h, t1.holder_change_24h,
    t1.price_change_24h, t1.volume_change_5m
  FROM first_seen f
  JOIN last_seen l ON f.ca = l.ca
  JOIN trending t1 ON f.ca = t1.ca AND f.first_ts = t1.ts
  JOIN trending t2 ON l.ca = t2.ca AND l.last_ts = t2.ts
  WHERE t1.mcap > 0 AND t2.mcap > 0 AND t1.bluechip_pct IS NOT NULL
)
SELECT
  CASE WHEN roi_pct > 100 THEN 'WINNER' ELSE 'LOSER' END as type,
  COUNT(*) as count,
  ROUND(AVG(mcap), 0) as avg_mcap,
  ROUND(AVG(holders), 0) as avg_holders,
  ROUND(AVG(bundler_pct), 2) as avg_bundler,
  ROUND(AVG(fresh_pct), 2) as avg_fresh,
  ROUND(AVG(top10_holder_pct), 2) as avg_top10,
  ROUND(AVG(holder_change_1h), 2) as avg_hc_1h,
  ROUND(AVG(price_change_24h), 2) as avg_pc_24h
FROM roi_calc
GROUP BY type;

-- Key insight: Winners have LOWER holder_change_1h (not pumping yet!)
-- Winners have LOWER price_change_24h (hasn't pumped yet!)

-- Analyze by ROI category
WITH first_seen AS (
  SELECT ca, symbol, MIN(ts) as first_ts FROM trending GROUP BY ca
),
last_seen AS (
  SELECT ca, MAX(ts) as last_ts FROM trending GROUP BY ca
),
roi_calc AS (
  SELECT
    ROUND((t2.mcap - t1.mcap) / t1.mcap * 100, 2) as roi_pct,
    t1.bluechip_pct, t1.bundler_pct, t1.fresh_pct,
    t1.bot_degen_pct, t1.top10_holder_pct,
    t1.holders, t1.mcap as initial_mcap
  FROM first_seen f
  JOIN last_seen l ON f.ca = l.ca
  JOIN trending t1 ON f.ca = t1.ca AND f.first_ts = t1.ts
  JOIN trending t2 ON l.ca = t2.ca AND l.last_ts = t2.ts
  WHERE t1.mcap > 0 AND t2.mcap > 0 AND t1.bluechip_pct IS NOT NULL
)
SELECT
  CASE
    WHEN roi_pct > 100 THEN 'WINNERS (>100%)'
    WHEN roi_pct > 0 THEN 'GAINERS (0-100%)'
    WHEN roi_pct > -50 THEN 'LOSERS (-50-0%)'
    ELSE 'RUGGED (<-50%)'
  END as category,
  COUNT(*) as count,
  ROUND(AVG(bundler_pct), 2) as avg_bundler,
  ROUND(AVG(fresh_pct), 2) as avg_fresh,
  ROUND(AVG(bot_degen_pct), 2) as avg_bot_degen,
  ROUND(AVG(top10_holder_pct), 2) as avg_top10,
  ROUND(AVG(holders), 0) as avg_holders,
  ROUND(AVG(initial_mcap), 0) as avg_mcap
FROM roi_calc
GROUP BY category
ORDER BY avg_bundler;

-- Key findings:
-- RUGGED tokens: HIGH bundler (21%), HIGH fresh (11%), HIGH bot_degen (26%)
-- WINNERS: moderate bundler (16%), LOW fresh (5%), moderate bot_degen (21%)
