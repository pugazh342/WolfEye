from scapy.all import sniff, IP, TCP, UDP, ICMP
from .database import SessionLocal, PacketLog, init_db
import threading
import time

# Initialize DB when this module is imported
init_db()

def process_packet(packet):
    """
    Callback function that runs for EVERY packet captured.
    """
    if IP in packet:
        src_ip = packet[IP].src
        dst_ip = packet[IP].dst
        size = len(packet)
        
        # Determine Protocol
        protocol = "OTHER"
        if TCP in packet:
            protocol = "TCP"
        elif UDP in packet:
            protocol = "UDP"
        elif ICMP in packet:
            protocol = "ICMP"

        # Save to Database
        session = SessionLocal()
        try:
            new_packet = PacketLog(
                src_ip=src_ip,
                dst_ip=dst_ip,
                protocol=protocol,
                size=size
            )
            session.add(new_packet)
            session.commit()
            
            # Print to console so we know it's working
            print(f"📡 [Captured] {protocol} | {src_ip} -> {dst_ip} | {size} bytes")
            
        except Exception as e:
            print(f"❌ Error saving packet: {e}")
        finally:
            session.close()

def start_sniffer(interface=None):
    """
    Starts the sniffing process in a separate thread.
    """
    print(f"🐺 WolfEye Listener started... (Press Ctrl+C to stop)")
    # 'store=False' prevents keeping packets in RAM (prevents crash)
    sniff(prn=process_packet, store=False)

if __name__ == "__main__":
    # If run directly, start sniffing
    start_sniffer()