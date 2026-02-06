import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import time
from datetime import datetime

# --- CONFIGURATION ---
API_URL = "http://127.0.0.1:8000"
REFRESH_RATE = 2  # Seconds

st.set_page_config(
    page_title="WolfEye Sentinel",
    page_icon="🐺",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CSS STYLING ---
st.markdown("""
    <style>
    .stApp { background-color: #f8fafc; }
    h1, h2, h3 { color: #0f172a; font-family: 'Segoe UI', sans-serif; }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
    }
    </style>
""", unsafe_allow_html=True)

# --- SESSION STATE INITIALIZATION (The Memory) ---
if 'traffic_data' not in st.session_state:
    st.session_state.traffic_data = []

# --- API FUNCTIONS ---
def fetch_data(endpoint):
    try:
        response = requests.get(f"{API_URL}/{endpoint}", timeout=1)
        if response.status_code == 200:
            return response.json()
    except:
        return []
    return []

def get_stats():
    try:
        response = requests.get(f"{API_URL}/stats", timeout=1)
        if response.status_code == 200:
            return response.json().get("total_packets", 0)
    except:
        return 0
    return 0

# --- MAIN APP ---
def main():
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("🐺 WolfEye Sentinel")
        st.caption("Enterprise Network Intelligence Dashboard")
    with col2:
        st.markdown(f"**Status:** ✅ System Online")

    # Placeholders
    alert_placeholder = st.empty()
    kpi_placeholder = st.empty()
    charts_placeholder = st.empty()

    while True:
        # 1. Fetch New Data
        new_traffic = fetch_data("traffic")
        anomalies = fetch_data("anomalies")
        total_packets = get_stats()

        # 2. UPDATE MEMORY (The Fix)
        # Only update if we actually got data. 
        # If new_traffic is empty, we keep the old st.session_state.traffic_data!
        if new_traffic and len(new_traffic) > 0:
            st.session_state.traffic_data = new_traffic

        # 3. ALERTS
        with alert_placeholder.container():
            if anomalies:
                latest = anomalies[0]
                st.error(f"🚨 **SECURITY ALERT:** {len(anomalies)} Threats Detected!")
                st.markdown(f"""
                    <div style="background-color: #fef2f2; padding: 10px; border-left: 5px solid #ef4444; border-radius: 4px; margin-bottom: 10px;">
                        <span style="color: #991b1b; font-weight: bold;">LATEST THREAT:</span> 
                        {latest['src_ip']} sent {latest['size']} Bytes (Abnormal Spike)
                    </div>
                """, unsafe_allow_html=True)

        # 4. KPI CARDS
        with kpi_placeholder.container():
            k1, k2, k3 = st.columns(3)
            k1.metric("Total Packets", f"{total_packets:,}")
            k2.metric("Threat Level", "Elevated" if anomalies else "Secure", delta_color="inverse")
            k3.metric("Active Interface", "Wi-Fi 6", "Monitoring")

        # 5. CHARTS & DATA
        with charts_placeholder.container():
            c1, c2 = st.columns([2, 1])

            # --- LEFT: CHART ---
            with c1:
                st.subheader("Network Throughput")
                
                # Check MEMORY, not just the live variable
                if len(st.session_state.traffic_data) > 0:
                    try:
                        df = pd.DataFrame(st.session_state.traffic_data)
                        
                        # Clean Data
                        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
                        df['size'] = pd.to_numeric(df['size'], errors='coerce')
                        df = df.dropna(subset=['timestamp', 'size'])

                        if not df.empty:
                            fig = px.area(
                                df, 
                                x='timestamp', 
                                y='size',
                                template="plotly_white",
                                labels={'size': 'Bytes', 'timestamp': 'Time'}
                            )
                            fig.update_traces(line_color='#4f46e5', fill='tozeroy')
                            fig.update_layout(height=350, margin=dict(l=0, r=0, t=10, b=0))
                            
                            st.plotly_chart(fig, use_container_width=True, key=f"chart_{time.time()}")
                        else:
                            st.warning("Data format invalid.")
                    except Exception as e:
                        st.error(f"Chart Error: {e}")
                else:
                    st.info("Waiting for traffic flow...")

            # --- RIGHT: LOGS TABLE ---
            with c2:
                st.subheader("Global Traffic Logs")
                if len(st.session_state.traffic_data) > 0:
                    clean_data = []
                    for t in st.session_state.traffic_data[:10]:
                        geo = t.get('geo', {})
                        clean_data.append({
                            "Origin": f"{geo.get('flag', '🏳️')} {geo.get('country', 'Unknown')}",
                            "IP": t['src_ip'],
                            "Size": f"{t['size']} B",
                            "Type": t['protocol']
                        })
                    st.dataframe(pd.DataFrame(clean_data), hide_index=True, use_container_width=True)

        time.sleep(REFRESH_RATE)

if __name__ == "__main__":
    main()