import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

st.set_page_config(page_title="Log Intelligence Dashboard", layout="wide")
st.title("Log Intelligence & Device Monitoring Dashboard")

DB_PARAMS = {
    "host": "localhost",
    "database": "log_intelligence",
    "user": "de_user",
    "password": "de_password",
    "port": "5432"
}

def get_data(query):
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Помилка підключення до бази даних у Docker: {e}")
        return pd.DataFrame()


df_metrics = get_data("""
    SELECT d.device_id, d.device_type, 
           COUNT(e.event_id) AS total_events,
           SUM(CASE WHEN e.event_type = 'ERROR' THEN 1 ELSE 0 END) AS error_count,
           ROUND((SUM(CASE WHEN e.event_type = 'ERROR' THEN 1.0 ELSE 0.0 END) / COUNT(e.event_id)) * 100, 2) AS error_rate
    FROM devices d
    LEFT JOIN device_events e ON d.device_id = e.device_id
    GROUP BY d.device_id, d.device_type
""")

df_errors = get_data("""
    SELECT error_code, COUNT(*) AS count 
    FROM device_events 
    WHERE event_type = 'ERROR' AND error_code IS NOT NULL
    GROUP BY error_code 
    ORDER BY count DESC
""")

df_time = get_data("""
    SELECT DATE_TRUNC('minute', timestamp) AS event_time, event_type, COUNT(*) AS count
    FROM device_events
    GROUP BY event_time, event_type 
    ORDER BY event_time ASC
""")


if not df_metrics.empty:
    col1, col2, col3 = st.columns(3)
    col1.metric("Всього пристроїв у системі", len(df_metrics))
    col2.metric("Загальний об'єм логів", int(df_metrics["total_events"].sum()))
    col3.metric("Зафіксовано помилок", int(df_metrics["error_count"].sum()))

st.markdown("---")


left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Динаміка подій у часі")
    if not df_time.empty:
        fig_time = px.line(df_time, x="event_time", y="count", color="event_type",
                           labels={"event_time": "Час логування", "count": "Кількість подій"},
                           color_discrete_map={"INFO": "green", "WARNING": "orange", "ERROR": "red"})
        st.plotly_chart(fig_time, use_container_width=True)

with right_col:
    st.subheader("Найчастіші коди помилок")
    if not df_errors.empty:
        fig_err = px.bar(df_errors, x="error_code", y="count", text="count",
                         labels={"error_code": "Код помилки", "count": "Кількість інцидентів"},
                         color="error_code", color_discrete_sequence=px.colors.sequential.Reds_r)
        st.plotly_chart(fig_err, use_container_width=True)

st.markdown("---")


st.subheader("Режим пошуку несправностей")

if not df_metrics.empty:
    device_list = ["Всі пристрої"] + list(df_metrics["device_id"].unique())
    selected_device = st.selectbox("Оберіть конкретний пристрій для аналізу анамальних сплесків:", device_list)
    
    if selected_device == "Всі пристрої":
        fig_dev = px.bar(df_metrics, x="device_id", y="error_rate", color="device_type",
                         labels={"device_id": "ID Пристрою", "error_rate": "Error Rate (%)"},
                         title="Рівень відмов по всіх зареєстрованих пристроях")
        st.plotly_chart(fig_dev, use_container_width=True)
        st.dataframe(df_metrics, use_container_width=True)
    else:
        df_single_dev = get_data(f"""
            SELECT DATE_TRUNC('minute', timestamp) AS event_time,
                   SUM(CASE WHEN event_type = 'ERROR' THEN 1 ELSE 0 END) AS error_count
            FROM device_events
            WHERE device_id = '{selected_device}'
            GROUP BY event_time 
            ORDER BY event_time ASC
        """)
        if not df_single_dev.empty:
            fig_spike = px.area(df_single_dev, x="event_time", y="error_count",
                                title=f"Виявлення сплесків помилок  для пристрою {selected_device}",
                                labels={"event_time": "Часовий відрізок", "error_count": "Кількість помилок за хвилину"},
                                color_discrete_sequence=["red"])
            st.plotly_chart(fig_spike, use_container_width=True)