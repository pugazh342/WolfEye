from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

# 1. Create the database connection (SQLite)
DATABASE_URL = "sqlite:///./wolfeye.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Define the Table Schema
class PacketLog(Base):
    __tablename__ = "packet_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    src_ip = Column(String)
    dst_ip = Column(String)
    protocol = Column(String)
    size = Column(Integer)
    
    # We will use this later for the graph
    is_anomaly = Column(Boolean, default=False) 

# 3. Create the tables
def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully.")