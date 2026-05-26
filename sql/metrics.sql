SELECT 
    d.device_id,
    d.device_type,
    COUNT(e.event_id) AS total_events,
    SUM(CASE WHEN e.event_type = 'ERROR' THEN 1 ELSE 0 END) AS error_count,
    ROUND(
        (SUM(CASE WHEN e.event_type = 'ERROR' THEN 1.0 ELSE 0.0 END) / COUNT(e.event_id)) * 100, 
        2
    ) AS error_rate_percentage,
    CASE 
        WHEN COUNT(e.event_id) > 0 THEN 'ACTIVE' 
        ELSE 'INACTIVE' 
    END AS device_status
FROM devices d
LEFT JOIN device_events e ON d.device_id = e.device_id
GROUP BY d.device_id, d.device_type
ORDER BY error_rate_percentage DESC;

SELECT 
    error_code,
    COUNT(*) AS occurrence_count
FROM device_events
WHERE event_type = 'ERROR' AND error_code IS NOT NULL
GROUP BY error_code
ORDER BY occurrence_count DESC;

SELECT 
    DATE_TRUNC('hour', timestamp) AS log_hour,
    event_type,
    COUNT(*) AS event_count
FROM device_events
GROUP BY log_hour, event_type
ORDER BY log_hour DESC, event_count DESC;

WITH error_intervals AS (
    SELECT 
        device_id,
        timestamp AS current_error_time,
       
        LEAD(timestamp) OVER(PARTITION BY device_id ORDER BY timestamp) AS next_error_time
    FROM device_events
    WHERE event_type = 'ERROR'
),
calculated_diffs AS (
    SELECT 
        device_id,
        next_error_time - current_error_time AS time_between_errors
    FROM error_intervals
    WHERE next_error_time IS NOT NULL
)
SELECT 
    device_id,
    AVG(time_between_errors) AS mean_time_between_errors
FROM calculated_diffs
GROUP BY device_id
ORDER BY mean_time_between_errors ASC; 