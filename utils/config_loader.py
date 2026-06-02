import json
import os

def load_device_profile(profile_name):
    """
    Reads config.json and returns the configuration for a specific hardware profile.
    """
    config_path = "config.json"
    
    # Check if the config file actually exists before trying to open it
    if not os.path.exists(config_path):
        print(f"[-] Error: {config_path} not found.")
        return None

    try:
        with open(config_path, "r") as file:
            data = json.load(file)
            
        profiles = data.get("profiles", {})
        
        # Check if the requested profile exists in our JSON matrix
        if profile_name in profiles:
            return profiles[profile_name]
        else:
            print(f"[-] Error: Profile '{profile_name}' does not exist.")
            return None
            
    except json.JSONDecodeError:
        print("[-] Error: Failed to parse config.json. Check your JSON syntax.")
        return None
