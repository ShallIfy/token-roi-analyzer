-- ============================================
-- 01_data_exploration.sql
-- Initial data exploration and understanding
-- ============================================

-- Check table structure
.schema trending

-- Basic stats
SELECT
  'Total Records' as metric, COUNT(*) as value FROM trending
UNION ALL
SELECT 'Unique Tokens', COUNT(DISTINCT ca) FROM trending
UNION ALL
SELECT 'Date Range Start', MIN(datetime(ts, 'unixepoch')) FROM trending
UNION ALL
SELECT 'Date Range End', MAX(datetime(ts, 'unixepoch')) FROM trending
UNION ALL
SELECT 'Records with Smart Money Data', COUNT(*) FROM trending WHERE bluechip_pct IS NOT NULL;

-- Available columns for analysis
PRAGMA table_info(trending);

-- Distribution of key metrics
SELECT
  'bluechip_pct' as metric,
  ROUND(MIN(bluechip_pct), 2) as min_val,
  ROUND(AVG(bluechip_pct), 2) as avg_val,
  ROUND(MAX(bluechip_pct), 2) as max_val
FROM trending WHERE bluechip_pct IS NOT NULL
UNION ALL
SELECT 'bundler_pct', ROUND(MIN(bundler_pct), 2), ROUND(AVG(bundler_pct), 2), ROUND(MAX(bundler_pct), 2)
FROM trending WHERE bundler_pct IS NOT NULL
UNION ALL
SELECT 'fresh_pct', ROUND(MIN(fresh_pct), 2), ROUND(AVG(fresh_pct), 2), ROUND(MAX(fresh_pct), 2)
FROM trending WHERE fresh_pct IS NOT NULL
UNION ALL
SELECT 'top10_holder_pct', ROUND(MIN(top10_holder_pct), 2), ROUND(AVG(top10_holder_pct), 2), ROUND(MAX(top10_holder_pct), 2)
FROM trending WHERE top10_holder_pct IS NOT NULL
UNION ALL
SELECT 'bot_degen_pct', ROUND(MIN(bot_degen_pct), 2), ROUND(AVG(bot_degen_pct), 2), ROUND(MAX(bot_degen_pct), 2)
FROM trending WHERE bot_degen_pct IS NOT NULL;

-- Sample recent data
SELECT
  datetime(ts, 'unixepoch') as time,
  symbol,
  ROUND(mcap, 0) as mcap,
  holders,
  ROUND(bundler_pct, 1) as bundler,
  ROUND(top10_holder_pct, 1) as top10
FROM trending
WHERE bluechip_pct IS NOT NULL
ORDER BY ts DESC
LIMIT 10;
