CREATE TABLE IF NOT EXISTS devices (
    device_id VARCHAR(50) PRIMARY KEY,
    device_type VARCHAR(100) NOT NULL,
    first_seen TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS device_events (
    event_id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    device_id VARCHAR(50) REFERENCES devices(device_id),
    event_type VARCHAR(20) NOT NULL,
    message TEXT,
    error_code VARCHAR(20),
    duration_ms INT
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id SERIAL PRIMARY KEY,
    run_timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status VARCHAR(20) NOT NULL,
    total_processed INT DEFAULT 0,
    total_failed INT DEFAULT 0,
    error_message TEXT
);

CREATE INDEX IF NOT EXISTS idx_events_timestamp ON device_events (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_events_device_time ON device_events (device_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_events_type ON device_events (event_type);