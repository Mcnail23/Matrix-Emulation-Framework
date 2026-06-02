import threading
import time
import sys
import json
import ui.dashboard as db
from rich.live import Live
from ui.dashboard import make_full_layout
from core.tcp_listener import start_single_listener
from core.http_listener import start_http_listener

def load_all_profiles():
    """
    Loads all profiles on boot so background sockets can listen persistently.
    """
    profile_names = ["smart_car_ecu", "router", "sensor", "smartphone", "laptop"]
    loaded_data = {}
    for name in profile_names:
        try:
            with open(f"profiles/{name}.json", "r") as f:
                loaded_data[name] = json.load(f)
        except Exception:
            loaded_data[name] = {"ports": {}, "web": {"enabled": False}}
    return loaded_data

def run_deception_matrix(initial_profile, initial_name):
    """
    Spawns network listener routines across all profile matrices, 
    then passes foreground rendering duties to the hot-swap display grid.
    """
    shared_ui_logs = []
    db.CURRENT_PROFILE_NAME = initial_name
    
    all_profiles = load_all_profiles()
    active_ports = set()

    # 1. Spawn TCP listeners for every individual port across ALL device configurations
    for p_name, p_data in all_profiles.items():
        ports_config = p_data.get("ports", {})
        for port_str, banner in ports_config.items():
            try:
                port = int(port_str)
                # Ensure we don't try to bind the same port twice if profiles overlap
                if port not in active_ports and port != 8080: 
                    tcp_thread = threading.Thread(
                        target=start_single_listener,
                        args=(port, banner, p_name, shared_ui_logs),
                        daemon=True
                    )
                    tcp_thread.start()
                    active_ports.add(port)
            except ValueError:
                pass

        # 2. Spawn Web listeners if the configurations mandate them
        web_config = p_data.get("web", {})
        if web_config.get("enabled", False):
            web_port = web_config.get("port", 8080)
            if web_port not in active_ports:
                http_thread = threading.Thread(
                    target=start_http_listener,
                    args=(web_port, p_name, shared_ui_logs),
                    daemon=True
                )
                http_thread.start()
                active_ports.add(web_port)

    # 3. Enter terminal loop and hand over rendering to the live display manager
    try:
        with Live(make_full_layout(db.CURRENT_PROFILE_NAME, shared_ui_logs), screen=True, refresh_per_second=4) as live:
            while True:
                if db.PROFILE_SWITCH_REQUESTED:
                    db.PROFILE_SWITCH_REQUESTED = False
                    # Note: We keep the history intact so log events stay populated 
                    # when toggling panels, but filtering handles layout segmentation.
                
                # Filter log tracking array natively to keep display lines relevant to current target
                relevant_logs = [
                    log for log in shared_ui_logs 
                    if log[1] in all_profiles[db.CURRENT_PROFILE_NAME].get("ports", {}) or 
                    (log[1] == str(all_profiles[db.CURRENT_PROFILE_NAME].get("web", {}).get("port", 8080)) 
                     if all_profiles[db.CURRENT_PROFILE_NAME].get("web", {}).get("enabled", False) else False)
                ]
                
                live.update(make_full_layout(db.CURRENT_PROFILE_NAME, relevant_logs))
                time.sleep(0.2)
                
    except KeyboardInterrupt:
        sys.exit(0)
