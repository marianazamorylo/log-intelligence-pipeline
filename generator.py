import os
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

DEVICE_TYPES = ["IoT_Sensor_A", "Gateway_Main", "Edge_Compute_X"]
EVENT_TYPES = ["INFO", "WARNING", "ERROR"]

MESSAGES = {
    "INFO": ["Connection established", "Data sync successful", "Keep-alive ping sent", "Battery level normal"],
    "WARNING": ["High CPU utilization", "Memory threshold exceeded", "Delayed response from broker", "Weak signal strength"],
    "ERROR": ["ERR_001: Connection timeout", "ERR_002: Authentication failed", "ERR_003: Write permission denied", "ERR_004: Hardware failure"]
}

def generate_log_batch(num_records=150, anomaly_rate=0.12):
    """
    Генерує масив логів з реальними датами, девайсами та аномаліями.
    """
    logs = []
    
    devices_pool = [{"id": f"DEV-{i:03d}", "type": random.choice(DEVICE_TYPES)} for i in range(1, 11)]
    
    base_time = datetime.now(timezone.utc)
    
    for _ in range(num_records):
        event_type = random.choice(EVENT_TYPES)
        device = random.choice(devices_pool)
        
        timestamp = (base_time - timedelta(minutes=random.randint(0, 60))).isoformat().replace("+00:00", "Z")
        message = random.choice(MESSAGES[event_type])
        
        log_record = {
            "timestamp": timestamp,      
            "device_id": device["id"],    
            "device_type": device["type"],
            "event_type": event_type,     
            "message": message,           
            "duration_ms": random.randint(10, 500) if event_type == "INFO" else None
        }
        
        if random.random() < anomaly_rate:
            anomaly_type = random.choice(["missing_field", "invalid_record", "duplicate"])
            
            if anomaly_type == "missing_field":
                field_to_drop = random.choice(["timestamp", "device_id", "event_type"])
                log_record[field_to_drop] = None
                
            elif anomaly_type == "invalid_record":
                if random.choice([True, False]):
                    log_record["timestamp"] = "NOT_A_DATE_123"
                else:
                    log_record["event_type"] = "CRITICAL_EXPLOSION"
                    
            elif anomaly_type == "duplicate":
                logs.append(log_record.copy())
                
        logs.append(log_record)
        
    return logs

def save_logs_to_file(logs):
    """
    Зберігає згенеровані логи у новий JSON файл з унікальним ім'ям.
    """
    filename = f"logs_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
    filepath = RAW_DATA_DIR / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=4)
    
    print(f"Згенеровано записів: {len(logs)}")

if __name__ == "__main__":
    raw_logs = generate_log_batch()
    save_logs_to_file(raw_logs)