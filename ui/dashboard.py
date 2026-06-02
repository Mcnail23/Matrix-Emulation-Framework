import sys
import os
import json
from datetime import datetime
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.live import Live
from rich import box
from pynput import keyboard

console = Console()

# Global Runtime State Matrix
ALARM_MUTED = False
CURRENT_PROFILE_NAME = "smart_car_ecu"
PROFILE_SWITCH_REQUESTED = False  # Flag to signal background thread updates

def toggle_mute_or_profile(key):
    """
    Listens globally for keys to mute audio or swap active profiles on the fly.
    """
    global ALARM_MUTED, CURRENT_PROFILE_NAME, PROFILE_SWITCH_REQUESTED
    try:
        if key.char == 'm' or key.char == 'M':
            ALARM_MUTED = not ALARM_MUTED
        elif key.char == '1':
            CURRENT_PROFILE_NAME = "smart_car_ecu"
            PROFILE_SWITCH_REQUESTED = True
        elif key.char == '2':
            CURRENT_PROFILE_NAME = "router"
            PROFILE_SWITCH_REQUESTED = True
        elif key.char == '3':
            CURRENT_PROFILE_NAME = "sensor"
            PROFILE_SWITCH_REQUESTED = True
        elif key.char == '4':
            CURRENT_PROFILE_NAME = "smartphone"
            PROFILE_SWITCH_REQUESTED = True
        elif key.char == '5':
            CURRENT_PROFILE_NAME = "laptop"
            PROFILE_SWITCH_REQUESTED = True
    except AttributeError:
        pass

# Initialize global background key listener
listener = keyboard.Listener(on_press=toggle_mute_or_profile)
listener.start()

def trigger_audio_alarm():
    if not ALARM_MUTED:
        os.system("speaker-test -t sine -f 1500 -l 1 > /dev/null 2>&1 &")

def generate_header(profile_name):
    ascii_banner = (
        "██████   ██████   ██████  ██    ██ ███████     ███████ ███    ███ \n"
        "██   ██ ██    ██ ██       ██    ██ ██          ██      ████  ████ \n"
        "██████  ██    ██ ██   ███ ██    ██ █████       █████   ██ ████ ██ \n"
        "██   ██ ██    ██ ██    ██ ██    ██ ██          ██      ██  ██  ██ \n"
        "██   ██  ██████   ██████   ██████  ███████     ███████ ██      ██ \n"
    )
    grid = Table.grid(expand=True)
    grid.add_column(justify="center", ratio=1)
    grid.add_row(Text(ascii_banner, style="bold bright_yellow"))
    grid.add_row(Text(" 👑 DEVELOPER: SUDAIS AHMAD DURANI 👑 ", style="bold black on bright_cyan")) 
    
    return Panel(grid, style="bold bright_cyan", box=box.HEAVY)

def generate_device_icon_panel(has_alerts, current_p):
    """
    Renders dynamic custom ASCII representations depending on which profile is hot-swapped.
    """
    grid = Table.grid(expand=True)
    grid.add_column(justify="center")
    
    status_header = "[bold blink bright_red]⚠️⚠️ THREAT DETECTED ⚠️⚠️[/bold blink bright_red]" if has_alerts else "[bold bright_green]✅ ENGINE INTEGRITY SECURE[/bold bright_green]"
    
    if current_p == "smart_car_ecu":
        c = "bright_red" if has_alerts else "bright_cyan"
        device_ascii = f"       ______\n   " + f"  //  ||  \\\\\n" + f"____//___||___\\\\____\n" + f"(O)═══🌐 스마트카 ═══(O)\n" + f"   \\\\[═══]════[═══]//"
        title = "🚗 VEHICLE PROFILE"
    elif current_p == "router":
        c = "bright_red" if has_alerts else "bright_green"
        device_ascii = "     ┌──────────────┐\n     │  [📶]  [⚙️]  │\n  ═══╧══════════════╧═══\n  [ ══ ══ ══ ══ ══ ══ ]"
        title = "🌐 ROUTER MATRIX"
    elif current_p == "sensor":
        c = "bright_red" if has_alerts else "bright_yellow"
        device_ascii = "      ┌──────────┐\n      │  ⚡88.4% │\n      ├──────────┤\n      │ [📟] [⚙️] │\n      └──────────┘"
        title = "📟 SCADA SENSOR NODE"
    elif current_p == "smartphone":
        c = "bright_red" if has_alerts else "magenta"
        device_ascii = "     ┌─────────┐\n     │ 📱 ●    │\n     │ ├─────┤ │\n     │ │ LOG │ │\n     │ └─────┘ │\n     └─────────┘"
        title = "📱 SMARTPHONE DEVICE"
    else:  # Laptop
        c = "bright_red" if has_alerts else "white"
        device_ascii = "     ┌─────────────────┐\n     │ 💻 SUDAIS@KALI  │\n     │                 │\n     └─────────────────┘\n  ══════╧═══════════╧══════"
        title = "💻 LAPTOP WORKSTATION"

    full_string = f"{status_header}\n\n[bold {c}]{device_ascii}[/bold {c}]\n\n[bold yellow]ACTIVE: {current_p.upper()}[/bold yellow]"
    grid.add_row(Text.from_markup(full_string, justify="center"))
    
    return Panel(grid, style=f"bold {c}", box=box.HEAVY, title=title, title_align="center")

def generate_telemetry_panel():
    table = Table(show_header=False, expand=True, box=None)
    table.add_column("M", style="bold bright_green")
    table.add_column("V", style="bold white")
    
    table.add_row("🛰️ STATE:", "STABILIZED")
    table.add_row("⏳ TIME:", datetime.now().strftime("%H:%M:%S"))
    table.add_row("🔊 AUDIO:", "ONLINE" if not ALARM_MUTED else "MUTED")
    
    menu = (
        "[bold cyan][1][/bold cyan] Car  "
        "[bold cyan][2][/bold cyan] Router  "
        "[bold cyan][3][/bold cyan] Sensor\n"
        "[bold cyan][4][/bold cyan] Phone "
        "[bold cyan][5][/bold cyan] Laptop"
    )
    
    grid = Table.grid(expand=True)
    grid.add_row(Panel(table, box=box.SQUARE, style="green"))
    grid.add_row(Panel(Text.from_markup(menu, justify="center"), title="🎛️ HOT-SWAP PROFILE SELECTOR", style="yellow"))
    
    return Panel(grid, style="bold bright_green", box=box.HEAVY, title="📊 CONTROLS", title_align="center")

def make_full_layout(profile_name, log_records):
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=8), 
        Layout(name="body", ratio=1),
        Layout(name="footer", size=3)
    )
    layout["body"].split_row(
        Layout(name="sidebar", size=34),
        Layout(name="main_feed", ratio=1)
    )
    layout["sidebar"].split_column(
        Layout(name="gear_box", size=11), 
        Layout(name="telemetry", ratio=1)
    )
    
    events_table = Table(expand=True, box=None)
    events_table.add_column("🕒 TIMESTAMP", style="bold bright_cyan", width=12, justify="center")
    events_table.add_column("🔌 PORT", style="bold bright_magenta", width=8, justify="center")
    events_table.add_column("🌍 ATTACKER IP", style="bold bright_yellow", width=15, justify="center")
    events_table.add_column("📥 LOG DATA INTERCEPT TELEMETRY STREAM", style="bold white", justify="left")
    
    for item in log_records[-8:]:
        events_table.add_row(item[0], item[1], item[2], item[3])
        
    has_alerts = len(log_records) > 0
        
    layout["header"].update(generate_header(profile_name))
    layout["gear_box"].update(generate_device_icon_panel(has_alerts, profile_name)) 
    layout["telemetry"].update(generate_telemetry_panel())
    
    layout["main_feed"].update(Panel(
        events_table, 
        style="bold bright_red", 
        box=box.HEAVY,
        title=f"🚨 INTERCEPTION MONITOR MATRIX | DEVICE PROFILE: [bold yellow]{profile_name.upper()}[/bold yellow]", 
        title_align="left"
    ))
    
    # Your name signature successfully locked here in high-contrast background bar
    layout["footer"].update(Panel(
        Text("👑 CORE DEVELOPER: SUDAIS AHMAD DURANI 👑  |  CONTROLS: [M] Mute  |  [1-5] Hot-Swap  |  [Ctrl+C] Exit", justify="center", style="bold black on bright_cyan"),
        style="bold bright_cyan", 
        box=box.SQUARE
    ))
    
    return layout
