import os
import glob
import json
import re
import logging
import pandas as pd
import psycopg2
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / "pipeline.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"), 
        logging.StreamHandler() 
    ]
)

RAW_DATA_DIR = BASE_DIR / "data" / "raw"
DB_PARAMS = {
    "host": "localhost",
    "database": "log_intelligence",
    "user": "de_user",
    "password": "de_password",
    "port": "5432"
}

def load_latest_file():
    """Знаходить найновіший JSON-файл у папці data/raw"""
    files = glob.glob(os.path.join(RAW_DATA_DIR, "*.json"))
    if not files:
        logging.warning("Жодних файлів логів не знайдено в папці data/raw")
        return None
    latest_file = max(files, key=os.path.getmtime)
    logging.info(f"Знайдено файл для обробки: {latest_file}")
    return latest_file

def log_run_status(status, processed=0, failed=0, err_msg=None):
    """Записує статус запуску пайплайну в базу даних (Monitoring)"""
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO pipeline_runs (status, total_processed, total_failed, error_message)
            VALUES (%s, %s, %s, %s);
        """, (status, processed, failed, err_msg))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        logging.error(f"Не вдалося записати статус запуску в БД: {e}")

def run_etl():
    logging.info("Запуск ETL пайплайну")
    file_path = load_latest_file()
    if not file_path:
        log_run_status("FAILED", err_msg="No raw files found")
        return

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
    except Exception as e:
        logging.error(f"Помилка читання JSON файлу: {e}")
        log_run_status("FAILED", err_msg=f"JSON read error: {e}")
        return

    df = pd.DataFrame(raw_data)
    total_records = len(df)
    logging.info(f"Всього записів у сирому файлі: {total_records}")

    # Метрики якості даних (Data Quality Tracking)
    df_no_dup = df.drop_duplicates()
    dup_count = total_records - len(df_no_dup)
    logging.info(f"Видалено дублікатів: {dup_count}")

    df_clean_subset = df_no_dup.dropna(subset=["timestamp", "device_id", "event_type"])
    null_count = len(df_no_dup) - len(df_clean_subset)
    logging.info(f"Видалено записів з пустими критичними полями: {null_count}")

    valid_rows = []
    failed_records = dup_count + null_count 

    logging.info("Старт валідації та очищення рядків")
    for idx, row in df_clean_subset.iterrows():
        if row["event_type"] not in ["INFO", "WARNING", "ERROR"]:
            failed_records += 1
            continue 
            
        try:
            dt = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
            
            error_code = None
            if row["event_type"] == "ERROR" and row["message"]:
                match = re.search(r'(ERR_\d+)', row["message"])
                if match:
                    error_code = match.group(1)

            valid_rows.append({
                "timestamp": dt,
                "device_id": row["device_id"],
                "device_type": row["device_type"],
                "event_type": row["event_type"],
                "message": row["message"],
                "error_code": error_code,
                "duration_ms": int(row["duration_ms"]) if pd.notna(row["duration_ms"]) else None
            })
        except ValueError:
            failed_records += 1
            continue

    df_clean = pd.DataFrame(valid_rows)
    processed_records = len(df_clean)

    logging.info(f"Трансформацію завершено. Успішних рядків: {processed_records}, Поламаних/Відсіяних: {failed_records}")

    try:
        logging.info("Підключення до PostgreSQL у Docker для завантаження даних")
        conn = psycopg2.connect(**DB_PARAMS)
        cursor = conn.cursor()

        devices_df = df_clean[["device_id", "device_type"]].drop_duplicates()
        for _, row in devices_df.iterrows():
            cursor.execute("""
                INSERT INTO devices (device_id, device_type, first_seen)
                VALUES (%s, %s, %s)
                ON CONFLICT (device_id) DO NOTHING;
            """, (row["device_id"], row["device_type"], datetime.now(timezone.utc)))

        for _, row in df_clean.iterrows():
            duration = None
            if pd.notna(row["duration_ms"]):
                duration = int(row["duration_ms"])

            cursor.execute("""
                INSERT INTO device_events (timestamp, device_id, event_type, message, error_code, duration_ms)
                VALUES (%s, %s, %s, %s, %s, %s);
            """, (row["timestamp"], row["device_id"], row["event_type"], row["message"], row["error_code"], duration))

        conn.commit()
        logging.info("Дані успішно завантажено в базу Postgres. Транзакція зафіксована.")
        
        log_run_status("SUCCESS", processed=processed_records, failed=failed_records)

    except Exception as e:
        logging.error(f"Помилка під час завантаження в БД: {e}")
        log_run_status("FAILED", processed=processed_records, failed=failed_records, err_msg=str(e))
    finally:
        if 'conn' in locals() and conn:
            cursor.close()
            conn.close()
            logging.info("З'єднання з БД безпечно закрито.")

        THRESHOLD_PERCENTAGE = 30.0  
        if processed_records > 0:
            error_rate = (df_clean[df_clean["event_type"] == "ERROR"].shape[0] / processed_records) * 100
            if error_rate > THRESHOLD_PERCENTAGE:
                logging.critical(
                    f"\n"
                    f" ALERT SIMULATION TRIGGERED\n"
                    f"CRITICAL: Error rate for this batch is {error_rate:.2f}% (Threshold: {THRESHOLD_PERCENTAGE}%)\n"
                )

if __name__ == "__main__":
    run_etl()

