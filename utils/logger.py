from datetime import datetime
import os

def log_incident(port, remote_ip, data_type, payload):
    """
    Saves incident data dynamically into a local log file.
    Tracks timestamps, attacker IP, port, and interaction payloads.
    """
    log_filename = "emulator_activity.log"
    
    # Generate a clean, structured timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Format the log line perfectly for threat intelligence tracking
    log_entry = f"[{timestamp}] | IP: {remote_ip} | PORT: {port} | TYPE: {data_type} | PAYLOAD: {payload}\n"
    
    try:
        # Append the line to the file, creating it automatically if it's missing
        with open(log_filename, "a", encoding="utf-8") as log_file:
            log_file.write(log_entry)
    except Exception as e:
        print(f"[-] Forensic logging failed: {e}")
