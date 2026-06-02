#!/usr/bin/env python3
import sys
import json
import os
from core.manager import run_deception_matrix

def load_profile(profile_path):
    """
    Safely handles reading the chosen JSON asset profile matrix.
    """
    if not os.path.exists(profile_path):
        print(f"[-] Error: Target profile configuration asset '{profile_path}' not found.")
        sys.exit(1)
    try:
        with open(profile_path, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"[-] Error: Profile formatting error. Verify JSON alignment inside '{profile_path}'.")
        sys.exit(1)

def main():
    # Fallback to the target profile if no argument is explicitly provided over CLI
    profile_target = "profiles/smart_car_ecu.json"
    
    if len(sys.argv) > 1:
        profile_target = sys.argv[1]
        
    profile_name = os.path.splitext(os.path.basename(profile_target))[0]
    
    # Read device configs
    profile_data = load_profile(profile_target)
    
    # Hand off execution directly to the full-screen layout engine
    run_deception_matrix(profile_data, profile_name)

if __name__ == "__main__":
    main()
