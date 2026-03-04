#!/usr/bin/env python3
"""
Thunderstorm Terminal Animation
A visible lightning and thunder effect for your terminal
"""

import os
import sys
import random
import time
import json
import shutil
from datetime import datetime

# Configuration
CONFIG_FILE = os.path.expanduser("~/.thunderstorm_config")

DEFAULT_SETTINGS = {
    "intensity": 50,
    "frequency": 30,
}

RESET = "\033[0m"
BOLD = "\033[1m"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    return DEFAULT_SETTINGS.copy()

def save_config(settings):
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(settings, f, indent=2)
    except:
        pass

def clear_screen():
    os.system('clear' if os.name == 'posix' else 'cls')

def get_terminal_size():
    try:
        size = shutil.get_terminal_size()
        return size.lines, size.columns
    except:
        return 24, 80

def print_thunderstorm_frame(intensity, width=80, height=24):
    """Print one frame of the thunderstorm animation."""
    # Background color based on random choice
    bg_colors = [
        "\033[48;5;0m",      # Black
        "\033[48;5;17m",     # Dark Blue
        "\033[48;5;52m",     # Dark Red
        "\033[48;5;53m",     # Dark Magenta
        "\033[48;5;54m",     # Dark Cyan
    ]
    bg = random.choice(bg_colors)

    # Clear screen with background
    print(f"{bg}{RESET}", end='', flush=True)
    print(f"\033[2J", end='', flush=True)

    # Title
    title = " THUNDERSTORM TERMINAL "
    title_color = "\033[38;5;226m"  # Yellow
    print(f"\033[1;33;40m{BOLD}{title_color}{title}{RESET}", flush=True)

    # Generate and draw lightning bolts
    num_bolts = max(1, intensity // 25)

    for _ in range(num_bolts):
        start_x = random.randint(20, 60)
        start_y = random.randint(3, 8)
        length = random.randint(5, 12)

        # Draw lightning bolt with bright colors
        lightning_colors = [
            "\033[38;5;255m",  # White
            "\033[38;5;226m",  # Yellow
            "\033[38;5;45m",   # Electric Blue
        ]
        color = random.choice(lightning_colors)

        x = start_x
        y = start_y

        for i in range(length):
            # Print lightning bolt character
            print(f"\033[{y};{x}H{color}|{RESET}", end='', flush=True)

            # Random branches
            if random.random() < 0.4 and i > 2:
                branch_len = random.randint(2, 4)
                branch_x = x + random.choice([-1, 1]) * random.randint(1, 2)
                for b in range(branch_len):
                    print(f"\033[{y + i + b};{branch_x + b}H{color}-{RESET}", end='', flush=True)

            # Move for zigzag
            x += random.randint(-2, 2)
            y += random.randint(1, 2)

            x = max(2, min(width - 2, x))
            y = min(height - 3, y)

    # Thunder messages occasionally
    if random.random() < 0.4:
        thunder_msgs = ["BOOM!", "CRACK!", "THUNDER!", "SKY TEAR!", "ELECTRIC!"]
        msg = random.choice(thunder_msgs)
        msg_color = random.choice(lightning_colors)
        msg_y = random.randint(12, 16)
        msg_x = (width - len(msg)) // 2
        print(f"\033[{msg_y};{msg_x}H{msg_color}{BOLD}{msg}{RESET}", end='', flush=True)

    # Settings help at bottom
    print(f"\033[23;20H\033[94m [S] Settings  [Q] Quit  [Space] Force Lightning {RESET}", flush=True)

def main():
    args = sys.argv[1:]
    intensity = 50
    test_mode = False

    for arg in args:
        if arg == '--help' or arg == '-h':
            print("""
Thunderstorm Terminal Animation

Usage: python3 thunderstorm.py [options]

Options:
  --intensity N   Set intensity level (0-100, default: 50)
  --test          Run a brief test animation (10 seconds)

Controls:
  s               Open settings menu
  q               Quit
  space           Force lightning flash

Examples:
  python3 thunderstorm.py
  python3 thunderstorm.py --intensity 80
  python3 thunderstorm.py --test
""")
            sys.exit(0)
        elif arg == '--test':
            test_mode = True
        elif arg == '--intensity' or arg == '-i':
            if len(args) > args.index(arg) + 1:
                try:
                    intensity = int(args[args.index(arg) + 1])
                    if not 0 <= intensity <= 100:
                        print("Error: Intensity must be between 0 and 100")
                        sys.exit(1)
                except ValueError:
                    print("Error: Invalid intensity value")
                    sys.exit(1)

    if test_mode:
        print("Starting test animation (10 seconds)...")
        time.sleep(2)
        duration = 10
    else:
        duration = None

    settings = load_config()
    settings['intensity'] = intensity
    save_config(settings)

    clear_screen()

    start_time = time.time()

    try:
        while True:
            if duration and (time.time() - start_time) > duration:
                break

            print_thunderstorm_frame(intensity)

            # Sleep based on intensity
            sleep_time = max(0.1, 0.5 - (intensity / 200))
            time.sleep(sleep_time)

    except KeyboardInterrupt:
        pass
    finally:
        clear_screen()
        print("Thunderstorm animation ended.")

if __name__ == "__main__":
    main()
