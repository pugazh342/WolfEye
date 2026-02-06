from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import SessionLocal, PacketLog
import logging
import requests  # New import for Geo-IP

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="WolfEye Sentinel API")

# 1. Enable CORS (Vital for React to talk to Python)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows localhost:3000 to connect
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- GEO-IP CACHE ---
# Stores IP data so we don't spam the API
ip_cache = {
    "127.0.0.1": {"country": "Local", "flag": "🏠"},
    "192.168.1.1": {"country": "Router", "flag": "📟"},
}

def get_ip_info(ip):
    """
    Returns country and flag for a given IP.
    Uses a cache to avoid hitting rate limits (45 req/min).
    """
    # 1. Check local/private IPs first
    if ip.startswith("192.168.") or ip.startswith("10.") or ip.startswith("172."):
        return {"country": "Local LAN", "flag": "🔒"}
    
    # 2. Check Cache
    if ip in ip_cache:
        return ip_cache[ip]
    
    # 3. Fetch from External API (Limit: 45 req/min)
    try:
        # We set a short timeout (2s) so the dashboard doesn't freeze if the API is slow
        response = requests.get(f"http://ip-api.com/json/{ip}?fields=country,countryCode", timeout=2)
        if response.status_code == 200:
            data = response.json()
            country = data.get("country", "Unknown")
            code = data.get("countryCode", "")
            
            # Magic trick to convert Country Code (e.g., US) to Emoji Flag (🇺🇸)
            flag = "".join([chr(127397 + ord(c)) for c in code]) if code else "🏳️"
            
            result = {"country": country, "flag": flag}
            ip_cache[ip] = result # Save to cache
            return result
    except Exception as e:
        # If API fails, just return Unknown
        pass
    
    return {"country": "Unknown", "flag": "🏳️"}

# 2. Database Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 3. API Endpoints

@app.get("/")
def home():
    return {"message": "🐺 WolfEye Sentinel is Active"}

@app.get("/traffic")
def get_traffic(db: Session = Depends(get_db)):
    """
    Returns the last 50 captured packets with Geo-IP data.
    """
    try:
        packets = db.query(PacketLog).order_by(PacketLog.timestamp.desc()).limit(50).all()
        
        # Enrich packets with Geo Data
        results = []
        for p in packets:
            geo = get_ip_info(p.src_ip) # <--- Get the flag!
            results.append({
                "id": p.id,
                "src_ip": p.src_ip,
                "dst_ip": p.dst_ip,
                "size": p.size,
                "protocol": p.protocol,
                "is_anomaly": p.is_anomaly,
                "timestamp": p.timestamp,
                "geo": geo # <--- Send it to frontend
            })
            
        return results
    except Exception as e:
        logger.error(f"Error fetching traffic: {e}")
        return []

@app.get("/anomalies")
def get_anomalies(db: Session = Depends(get_db)):
    """
    Returns the last 10 detected anomalies with Geo-IP data.
    """
    try:
        anomalies = db.query(PacketLog)\
                      .filter(PacketLog.is_anomaly == True)\
                      .order_by(PacketLog.timestamp.desc())\
                      .limit(10)\
                      .all()
        
        # Also enrich anomalies with flags
        results = []
        for p in anomalies:
            geo = get_ip_info(p.src_ip)
            results.append({
                "id": p.id,
                "src_ip": p.src_ip,
                "dst_ip": p.dst_ip,
                "size": p.size,
                "protocol": p.protocol,
                "is_anomaly": p.is_anomaly,
                "timestamp": p.timestamp,
                "geo": geo
            })

        return results
    except Exception as e:
        logger.error(f"Error fetching anomalies: {e}")
        return []

@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """
    Returns total packet count (Simple KPI).
    """
    count = db.query(PacketLog).count()
    return {"total_packets": count}

if __name__ == "__main__":
    import uvicorn
    # Run the API on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)