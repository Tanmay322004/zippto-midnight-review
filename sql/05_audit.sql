-- "before" and "after" refer to the working order stream at that step.
-- The first two repairs overlap. Refunds are retained in a separate relation.
WITH stages AS (
 SELECT (SELECT count(*) FROM raw) AS r,(SELECT count(*) FROM events) AS e,
        (SELECT count(*) FROM production) AS p,(SELECT count(*) FROM delivered) AS d,
        (SELECT count(*) FROM refunds) AS f,(SELECT count(*) FROM fact) AS l
)
SELECT 1 AS step,'Mixed timestamps' AS issue,r AS rows_in,
 (SELECT countif(is_utc) FROM raw) AS affected,r AS rows_out,
 'Convert Z to Asia/Kolkata. App times are already IST.' AS action FROM stages
UNION ALL SELECT 2,'City aliases',r,(SELECT countif(raw_city<>city) FROM normalized),r,
 'Use canonical store city. Cross-check customer and rider.' FROM stages
UNION ALL SELECT 3,'Duplicate events',r,r-e,e,'Retain one normalized record per event ID, preserving -R.' FROM stages
UNION ALL SELECT 4,'Tests',e,e-p,p,'Exclude is_test on unique events.' FROM stages
UNION ALL SELECT 5,'Cancellations',p,p-d-f,d+f,'Exclude CANCELLED from the delivery stream.' FROM stages
UNION ALL SELECT 6,'Refund lines',d+f,f,d,'Link -R to the sale. Keep positive refund amount on its original order.' FROM stages
UNION ALL SELECT 7,'Launch filter',d,d-l,l,'Keep prelaunch for Q1 and baseline checks only.' FROM stages
ORDER BY step;
