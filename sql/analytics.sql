SELECT 
    d.device_id,
    d.device_type,
    COUNT(e.event_id) AS total_events,
    SUM(CASE WHEN e.event_type = 'ERROR' THEN 1 ELSE 0 END) AS error_count,
    ROUND(AVG(e.duration_ms), 2) AS avg_duration_ms
FROM devices d
LEFT JOIN device_events e ON d.device_id = e.device_id
GROUP BY d.device_id, d.device_type
ORDER BY error_count DESC;