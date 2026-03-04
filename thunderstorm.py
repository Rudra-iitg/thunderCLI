#!/usr/bin/env python3
"""
Thunderstorm Terminal Animation
Realistic random lightning and thunder effects for your terminal

Usage: python3 thunderstorm.py [--intensity N] [--test]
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
    "intensity": 50,      # 0-100: Lightning brightness/frequency
    "frequency": 30,      # Seconds between thunder events
    "brightness": 80,     # 0-100: Screen brightness
    "thunder_delay": 0.3, # Delay between flash and thunder sound visual
}

# ANSI escape codes
RESET = "\033[0m"
BOLD = "\033[1m"


def load_config():
    """Load settings from config file."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return DEFAULT_SETTINGS.copy()


def save_config(settings):
    """Save settings to config file."""
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(settings, f, indent=2)
    except IOError:
        pass


class ThunderstormAnimation:
    """Main animation controller - works in standard terminal."""

    def __init__(self, intensity=50):
        self.settings = load_config()
        self.settings['intensity'] = intensity
        self.lightning_bolts = []
        self.last_thunder = time.time()
        self.flash_active = False
        self.flash_timer = 0

    def clear_screen(self):
        """Clear the terminal screen."""
        os.system('clear' if os.name == 'posix' else 'cls')

    def get_terminal_size(self):
        """Get terminal dimensions."""
        try:
            size = shutil.get_terminal_size()
            return size.lines, size.columns
        except:
            return 24, 80

    def get_lightning_color(self, intensity):
        """Get random lightning color based on intensity."""
        colors = [
            (255, 255, 255),  # White
            (255, 255, 200),  # Yellowish
            (200, 255, 255),  # Cyan
            (255, 255, 150),  # Bright Yellow
            (220, 240, 255),  # Ice White
        ]
        if intensity > 70:
            colors.extend([
                (255, 100, 255),  # Electric Purple
                (100, 255, 255),  # Deep Cyan
            ])
        return random.choice(colors)

    def get_thunder_color(self):
        """Get random thunder background color."""
        colors = [
            (0, 0, 0),        # Black
            (0, 0, 30),       # Dark Blue
            (30, 0, 0),       # Dark Red
            (20, 0, 20),      # Dark Purple
            (0, 10, 20),      # Dark Teal
        ]
        return random.choice(colors)

    def generate_lightning_bolt(self, width=80, height=24):
        """Generate a lightning bolt as list of (y, x, char) tuples."""
        start_x = random.randint(width // 3, width // 3 * 2)
        start_y = 1
        length = random.randint(8, 15)
        bolt_chars = []

        x = start_x
        y = start_y

        for i in range(length):
            bolt_chars.append((y, x, '|'))

            # Random branch
            if random.random() < 0.3 and i > 2:
                branch_len = random.randint(2, 5)
                branch_x = x + random.choice([-1, 1]) * random.randint(1, 3)
                for b in range(branch_len):
                    bolt_chars.append((y + i + b, branch_x + b, '-'))

            # Move x for zigzag
            x += random.randint(-2, 2)
            y += random.randint(1, 2)

            # Keep within bounds
            x = max(1, min(width - 2, x))
            y = min(height - 2, y)

        return bolt_chars

    def print_with_shadow(self, text, intensity, height=24, width=80):
        """Print text with a lightning shadow effect."""
        shadow_offset = max(1, intensity // 25)

        # Print shadow
        shadow_y = min(height - 2, shadow_offset)
        print(f"\033[s{shadow_y};1H\033[2K", end='', flush=True)
        print(f"\033[{shadow_y};{shadow_offset}H{ text}", end='', flush=True)

        # Print main text
        print(f"\033[u{height};1H\033[2K", end='', flush=True)
        print(f"\033[1;37;40m{BOLD}{text}{RESET}", flush=True)

    def draw_thunder_text(self, intensity, height=24, width=80):
        """Draw thunder-themed text with shadow effect."""
        texts = [
            f" {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f" Thunderstorm Intensity: {intensity}%",
            " Nature's Power Unleashed",
        ]

        y = height - 3
        for text in texts:
            shadow_offset = max(1, intensity // 25)
            print(f"\033[{y + shadow_offset};{shadow_offset}H\033[90m{text}\033[0m", flush=True)
            print(f"\033[{y};1H\033[1;37;40m{BOLD}{text}{RESET}", flush=True)
            y += 1

    def draw_title(self, height=24, width=80):
        """Draw the title with effects."""
        title = " THUNDERSTORM TERMINAL "
        y = 0
        shadow_offset = max(1, self.settings['intensity'] // 25)

        print(f"\033[{y};{(width - len(title)) // 2}H\033[1;33;40m{BOLD}{title}{RESET}", flush=True)

    def draw_help(self, height=24, width=80):
        """Draw help text."""
        help_text = " [S] Settings  [Q] Quit  [Space] Force Lightning "
        print(f"\033[{height - 1};{(width - len(help_text)) // 2}H\033[94m{help_text}\033[0m", flush=True)

    def process_input(self):
        """Process keyboard input (non-blocking)."""
        try:
            import select
            i, o, e = select.select([sys.stdin], [], [], 0.01)
            if i:
                key = sys.stdin.read(1).lower()
                if key == 's':
                    return 'settings'
                elif key == 'q':
                    return 'quit'
                elif key == ' ':
                    return 'lightning'
        except:
            pass
        return None

    def run(self, duration=None):
        """Main animation loop."""
        height, width = self.get_terminal_size()
        print("\033[2J\033[H", end='', flush=True)  # Clear screen

        try:
            import termios
            import tty
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            tty.setcbreak(fd)
        except:
            old_settings = None

        start_time = time.time()

        try:
            while True:
                # Check duration
                if duration and (time.time() - start_time) > duration:
                    break

                # Clear with thunder background
                bg = self.get_thunder_color()
                bg_code = f"\033[48;2;{bg[0]};{bg[1]};{bg[2]}m"
                print(f"{bg_code}\033[2J\033[H", end='', flush=True)

                # Process input
                input_result = self.process_input()
                if input_result == 'quit':
                    break
                elif input_result == 'settings':
                    self.show_settings()
                    height, width = self.get_terminal_size()
                    continue
                elif input_result == 'lightning':
                    pass  # Force lightning

                # Draw title
                self.draw_title(height, width)

                # Generate and draw lightning
                intensity = self.settings['intensity']
                bolt_chance = intensity / 100.0

                if random.random() < bolt_chance:
                    num_bolts = max(1, intensity // 25)
                    bolt_chars = []
                    for _ in range(num_bolts):
                        bolt = self.generate_lightning_bolt(width, height)
                        bolt_chars.extend(bolt)

                    # Draw bolts with flash
                    color = self.get_lightning_color(intensity)
                    flash_code = f"\033[38;2;{color[0]};{color[1]};{color[2]}m"
                    print(f"\033[1;37;40m{BOLD}", end='', flush=True)

                    for y, x, char in bolt_chars:
                        print(f"\033[{y};{x}H{char}", end='', flush=True)

                    print(f"\033[0m", end='', flush=True)

                    # Thunder message occasionally
                    if random.random() < 0.5:
                        thunder_msgs = ["BOOM!", "CRACK!", "THUNDER!", "SKY TEAR!", "ELECTRIC!"]
                        msg = random.choice(thunder_msgs)
                        msg_color = self.get_lightning_color(intensity)
                        msg_code = f"\033[38;2;{msg_color[0]};{msg_color[1]};{msg_color[2]}m"
                        print(f"\033[{height // 2};{(width - len(msg)) // 2}H{msg_code}{BOLD}{msg}{RESET}", flush=True)

                # Draw help
                self.draw_help(height, width)

                # Sleep based on intensity
                sleep_time = max(0.05, 0.2 - (intensity / 500))
                time.sleep(sleep_time)

        finally:
            if old_settings:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

        print("\033[0m\033[2J\033[H", flush=True)

    def show_settings(self):
        """Display settings menu."""
        self.clear_screen()
        height, width = self.get_terminal_size()

        print(f"\033[2J\033[H", end='', flush=True)
        print(f"\033[1;33;40m{BOLD}{'=' * 40}{RESET}", flush=True)
        print(f"\033[1;33;40m{BOLD}    THUNDERSTORM SETTINGS     {RESET}", flush=True)
        print(f"\033[1;33;40m{BOLD}{'=' * 40}{RESET}", flush=True)
        print(f"\033[0m", flush=True)

        print(f"\n  Current Settings:", flush=True)
        print(f"    Intensity:   {self.settings['intensity']} (0-100)", flush=True)
        print(f"    Frequency:   {self.settings['frequency']}s", flush=True)
        print(f"    Brightness:  {self.settings['brightness']}%", flush=True)

        print(f"\n  Controls:", flush=True)
        print(f"    1 - Change Intensity", flush=True)
        print(f"    2 - Change Frequency", flush=True)
        print(f"    3 - Reset to Defaults", flush=True)
        print(f"    Q - Back to Animation", flush=True)

        print(f"\033[0m", flush=True)

        try:
            choice = input("\n  Choose an option (1-3, Q): ").strip().lower()

            if choice == 'q':
                return
            elif choice == '1':
                new_val = input("  Enter intensity (0-100): ").strip()
                if new_val.isdigit() and 0 <= int(new_val) <= 100:
                    self.settings['intensity'] = int(new_val)
            elif choice == '2':
                new_val = input("  Enter frequency (5-120): ").strip()
                if new_val.isdigit() and 5 <= int(new_val) <= 120:
                    self.settings['frequency'] = int(new_val)
            elif choice == '3':
                self.settings = DEFAULT_SETTINGS.copy()

            save_config(self.settings)

        except (KeyboardInterrupt, EOFError):
            return


def print_usage():
    """Print usage information."""
    print("""
\033[1;33;40mThunderstorm Terminal Animation\033[0m

\033[1mUsage:\033[0m
  python3 thunderstorm.py [options]

\033[1mOptions:\033[0m
  --intensity N   Set intensity level (0-100, default: 50)
  --test          Run a brief test animation (10 seconds)
  --help          Show this help message

\033[1mControls:\033[0m
  s               Open settings menu
  q               Quit
  space           Force lightning flash

\033[1mExamples:\033[0m
  python3 thunderstorm.py
  python3 thunderstorm.py --intensity 80
  python3 thunderstorm.py --test

\033[1mConfig:\033[0m
  Settings are saved to: ~/.thunderstorm_config
""")


def main():
    """Main entry point."""
    args = sys.argv[1:]

    # Parse arguments
    intensity = 50
    test_mode = False

    for arg in args:
        if arg == '--help' or arg == '-h':
            print_usage()
            sys.exit(0)
        elif arg == '--test':
            test_mode = True
        elif arg == '--intensity' or arg == '-i':
            if len(args) > args.index(arg) + 1:
                try:
                    intensity = int(args[args.index(arg) + 1])
                    if not 0 <= intensity <= 100:
                        print("\033[31mError: Intensity must be between 0 and 100\033[0m")
                        sys.exit(1)
                except ValueError:
                    print("\033[31mError: Invalid intensity value\033[0m")
                    sys.exit(1)

    # Run animation
    if test_mode:
        print("\033[1;32mStarting test animation (10 seconds)...", flush=True)
        time.sleep(2)

    animation = ThunderstormAnimation(intensity=intensity)
    duration = 10 if test_mode else None

    animation.run(duration=duration)

    if test_mode:
        print("\033[1;32mTest complete!\033[0m")


if __name__ == "__main__":
    main()
