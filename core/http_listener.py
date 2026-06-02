import http.server
import socketserver
import threading
from datetime import datetime
from utils.logger import log_incident
from ui.dashboard import trigger_audio_alarm

# Global pointer to pass the live dashboard telemetry stream across background threads
_shared_ui_logs = None
_active_profile = ""

class RogueHTTPHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        """Overrides default logging to stop raw text from breaking the full-screen layout."""
        pass

    def do_GET(self):
        global _shared_ui_logs, _active_profile
        
        attacker_ip = self.client_address[0]
        timestamp = datetime.now().strftime("%H:%M:%S")
        payload_details = f"GET {self.path} {self.protocol_version}"
        
        # 1. Commit hit to our persistent storage log files
        log_incident(8080, attacker_ip, "HTTP_GET", payload_details)
        
        # 2. Inject threat telemetry directly into your full-screen dashboard live feed
        if _shared_ui_logs is not None:
            _shared_ui_logs.append((timestamp, "8080", attacker_ip, payload_details))
            
        # 3. Fire the custom electronic audio alarm pulse
        trigger_audio_alarm()
        
        # 4. Serve the deceptive response page back to the attacker
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.send_header("Server", "Apache/2.4.41 (Unix) OpenSSL/1.1.1d")
        self.end_headers()
        
        deceptive_html = (
            "<html><head><title>Index of /</title></head><body>"
            "<h2>Index of /</h2><hr><pre>"
            "<a href='firmware/'>firmware/</a>    2026-05-12 14:22  4.2M\n"
            "<a href='config/'>config/</a>        2026-06-01 09:11  1.1K\n"
            "</pre><hr></body></html>"
        )
        self.wfile.write(deceptive_html.encode("utf-8"))

def start_http_listener(port, device_name, ui_logs_reference):
    """
    Spins up the web honeypot loop bounded securely inside an independent process thread.
    """
    global _shared_ui_logs, _active_profile
    _shared_ui_logs = ui_logs_reference
    _active_profile = device_name
    
    # Allow socket reuse immediately on restart to prevent 'Port already in use' hang-ups
    socketserver.TCPServer.allow_reuse_address = True
    
    try:
        with socketserver.TCPServer(("0.0.0.0", port), RogueHTTPHandler) as httpd:
            httpd.serve_forever()
    except Exception as e:
        # Silently log errors to background profiles if critical socket conflicts occur
        pass
