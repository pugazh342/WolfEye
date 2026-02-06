import time
from sqlalchemy.orm import Session
from .database import SessionLocal, PacketLog
import numpy as np

def detect_anomalies():
    session = SessionLocal()
    try:
        # 1. Get a large sample for baseline (Last 2000 packets)
        packets = session.query(PacketLog).order_by(PacketLog.timestamp.desc()).limit(2000).all()
        
        if len(packets) < 100:
            print(f"⏳ Learning baseline... ({len(packets)}/100 packets)")
            return

        # 2. Extract Packet Sizes
        sizes = [p.size for p in packets]
        
        # 3. Calculate Stats
        mean_size = np.mean(sizes)
        std_dev = np.std(sizes)
        if std_dev == 0: std_dev = 1 # Prevent division by zero

        # 4. Check the most recent 20 packets for anomalies
        recent_packets = packets[:20]
        anomalies_found = 0
        
        for pkt in recent_packets:
            # Skip if already flagged
            if pkt.is_anomaly:
                continue
                
            # Z-Score Formula
            z_score = (pkt.size - mean_size) / std_dev
            
            # Threshold: 3 = 99.7% confidence it's an outlier
            if z_score > 3: 
                pkt.is_anomaly = True
                anomalies_found += 1
                print(f"🚨 ANOMALY! IP: {pkt.src_ip} | Size: {pkt.size} | Z-Score: {z_score:.2f}")

        # 5. Commit
        if anomalies_found > 0:
            session.commit()
            print(f"✅ Logged {anomalies_found} anomalies.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    print("🕵️ WolfEye AI Engine (Production Mode) Running...")
    while True:
        detect_anomalies()
        time.sleep(3)