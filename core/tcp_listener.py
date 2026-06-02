import socket
from datetime import datetime
from utils.logger import log_incident
from ui.dashboard import trigger_audio_alarm

def start_single_listener(port, banner, device_name, ui_logs_reference):
    """
    Spins up an independent socket server bound to background interaction threads.
    Pipes all intercepted string inputs into the full-screen layout.
    """
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind(("0.0.0.0", port))
        server_socket.listen(10)
        
        while True:
            client_socket, client_address = server_socket.accept()
            attacker_ip = client_address[0]
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # 1. Capture initial handshake connection hit
            log_incident(port, attacker_ip, "CONN_ATTEMPT", "Initial port hit")
            ui_logs_reference.append((timestamp, str(port), attacker_ip, "Handshake Established"))
            trigger_audio_alarm()
            
            try:
                # Send the customized deceptive service banner (e.g., Telnet prompt)
                client_socket.sendall(banner.encode('utf-8'))
                
                # Monitor up to 3 input strings from the attacker before disconnecting
                for attempt in range(3):
                    data = client_socket.recv(1024)
                    if not data:
                        break
                        
                    attacker_input = data.decode('utf-8', errors='ignore').strip()
                    if attacker_input:
                        current_ts = datetime.now().strftime("%H:%M:%S")
                        
                        # 2. Append incoming payload text directly into the live UI log feed
                        ui_logs_reference.append((current_ts, str(port), attacker_ip, f"Input: '{attacker_input}'"))
                        log_incident(port, attacker_ip, "INTERACTIVE_DATA", attacker_input)
                        trigger_audio_alarm()
                    
                    # Serve deceptive security error response to keep them guessing
                    client_socket.sendall(b"Error: Access Denied.\r\nUsername: ")
                    
            except Exception:
                pass
            finally:
                client_socket.close()
                
    except Exception:
        pass
    finally:
        server_socket.close()
