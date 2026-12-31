-- Top 5 Slowest Runs

SELECT seed, scenario, mean_total
FROM runs
ORDER BY mean_total DESC
LIMIT 5;

-- Total count for each scenario

SELECT scenario, COUNT(*) AS runs
FROM runs
GROUP BY scenario;

-- Statistics grouped by scenario

SELECT scenario,

ROUND(AVG(mean_total)::numeric, 2) AS avg_total,
ROUND(STDDEV(mean_total)::numeric, 2) AS spread,
ROUND(MAX(mean_total)::numeric, 2) AS max_wait,
ROUND(MIN(mean_total)::numeric, 2) AS min_wait

FROM runs
WHERE seed BETWEEN 1 AND 20
GROUP BY scenario;