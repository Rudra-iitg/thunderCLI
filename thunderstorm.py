#!/usr/bin/env python3
"""
Thunderstorm Terminal Animation
Realistic random lightning and thunder effects for your terminal
"""

import os
import sys
import random
import time
import json
import curses
from datetime import datetime

# Configuration
CONFIG_FILE = os.path.expanduser("~/.thunderstorm_config")

DEFAULT_SETTINGS = {
    "intensity": 50,      # 0-100: Lightning brightness/frequency
    "frequency": 30,      # Seconds between thunder events
    "brightness": 80,     # 0-100: Screen brightness
    "thunder_delay": 0.3, # Delay between flash and thunder sound visual
}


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


def get_lightning_color(intensity):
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


def get_thunder_color():
    """Get random thunder background color."""
    colors = [
        (0, 0, 0),        # Black
        (0, 0, 30),       # Dark Blue
        (30, 0, 0),       # Dark Red
        (20, 0, 20),      # Dark Purple
        (0, 10, 20),      # Dark Teal
    ]
    return random.choice(colors)


def draw_lightning_bolt(stdscr, intensity, start_x=None, start_y=None):
    """Draw a realistic lightning bolt using ASCII art."""
    height, width = stdscr.getmaxyx()

    if start_x is None:
        start_x = random.randint(width // 3, width // 3 * 2)
    if start_y is None:
        start_y = 1

    color_pair = random.randint(1, 5)
    color = get_lightning_color(intensity)

    # Lightning bolt path (zigzag)
    bolt_chars = []
    x = start_x
    y = start_y
    length = random.randint(8, 15)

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


def create_lightning_flash(intensity):
    """Create a full screen lightning flash effect."""
    flash_level = intensity / 100.0
    # Return the alpha level for flash
    return min(1.0, flash_level + 0.3)


def print_with_shadow(stdscr, y, x, text, intensity):
    """Print text with a lightning shadow effect."""
    color = get_lightning_color(intensity)
    shadow_offset = intensity // 25  # Shadow moves with intensity

    # Print shadow first
    shadow_color = curses.color_pair(1) if intensity < 50 else curses.color_pair(2)

    try:
        # Main text
        stdscr.addstr(y, x, text, curses.A_BOLD | curses.color_pair(3))
        # Shadow text
        if shadow_offset > 0 and y + shadow_offset < stdscr.getmaxyx()[0]:
            stdscr.addstr(y + shadow_offset, x + shadow_offset, text, shadow_color)
    except curses.error:
        pass


class ThunderstormAnimation:
    """Main animation controller."""

    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.settings = load_config()
        self.lightning_bolts = []
        self.last_thunder = time.time()
        self.flash_active = False
        self.flash_intensity = 0
        self.flash_timer = 0
        self.thunder_sound = ""

        # Initialize colors
        self.init_colors()

        # Hide cursor
        curses.curs_set(0)

    def init_colors(self):
        """Initialize color pairs."""
        curses.start_color()
        curses.use_default_colors()

        # Initialize 16 colors
        for i in range(16):
            curses.init_pair(i + 1, i, -1)

        # Custom lightning colors
        curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        curses.init_pair(3, curses.COLOR_CYAN, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
        curses.init_pair(5, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(6, curses.COLOR_RED, curses.COLOR_BLACK)

    def show_settings(self):
        """Display settings menu."""
        while True:
            self.stdscr.clear()
            height, width = self.stdscr.getmaxyx()

            title = " THUNDERSTORM SETTINGS "
            self.stdscr.addstr(2, (width - len(title)) // 2, title, curses.A_BOLD | curses.color_pair(2))

            # Display current settings
            settings_text = [
                f" Intensity: {self.settings['intensity']} (0-100)",
                f" Frequency: {self.settings['frequency']}s",
                f" Brightness: {self.settings['brightness']}%",
                "",
                " Controls:",
                "   1 - Change Intensity",
                "   2 - Change Frequency",
                "   3 - Reset to Defaults",
                "   Q - Back to Animation",
                "",
                " Tip: Higher intensity = more frequent/bright lightning",
            ]

            for i, line in enumerate(settings_text):
                y = 5 + i
                if y < height - 1:
                    self.stdscr.addstr(y, 4, line)

            self.stdscr.refresh()

            # Get input
            self.stdscr.nodelay(False)
            key = self.stdscr.getch()

            if key in (ord('q'), ord('Q')):
                return
            elif key == ord('1'):
                self._change_intensity()
            elif key == ord('2'):
                self._change_frequency()
            elif key == ord('3'):
                self.settings = DEFAULT_SETTINGS.copy()
                save_config(self.settings)

    def _change_intensity(self):
        """Change intensity setting."""
        self.stdscr.clear()
        height, width = self.stdscr.getmaxyx()

        self.stdscr.addstr(2, (width - 20) // 2, "CHANGE INTENSITY", curses.A_BOLD)
        self.stdscr.addstr(4, 4, "Enter intensity (0-100):")

        curses.echo()
        curses.curs_set(1)

        try:
            self.stdscr.nodelay(False)
            input_str = ""
            while True:
                self.stdscr.addstr(5, 4, f" Current: {input_str}")
                self.stdscr.refresh()

                key = self.stdscr.getch()
                if key == 10:  # Enter
                    break
                elif key == 27:  # Escape
                    return
                elif key == 127 or key == 8:  # Backspace
                    input_str = input_str[:-1]
                elif 48 <= key <= 57:  # Digit
                    input_str += chr(key)
                    if len(input_str) > 3:
                        input_str = input_str[:3]

            if input_str:
                val = int(input_str)
                if 0 <= val <= 100:
                    self.settings['intensity'] = val

        except (ValueError, KeyboardInterrupt):
            pass

        curses.noecho()
        curses.curs_set(0)
        save_config(self.settings)

    def _change_frequency(self):
        """Change frequency setting."""
        self.stdscr.clear()
        height, width = self.stdscr.getmaxyx()

        self.stdscr.addstr(2, (width - 21) // 2, "CHANGE FREQUENCY", curses.A_BOLD)
        self.stdscr.addstr(4, 4, "Enter frequency (5-120 seconds):")

        curses.echo()
        curses.curs_set(1)

        try:
            self.stdscr.nodelay(False)
            input_str = ""
            while True:
                self.stdscr.addstr(5, 4, f" Current: {input_str}")
                self.stdscr.refresh()

                key = self.stdscr.getch()
                if key == 10:
                    break
                elif key == 27:
                    return
                elif key == 127 or key == 8:
                    input_str = input_str[:-1]
                elif 48 <= key <= 57:
                    input_str += chr(key)
                    if len(input_str) > 3:
                        input_str = input_str[:3]

            if input_str:
                val = int(input_str)
                if 5 <= val <= 120:
                    self.settings['frequency'] = val

        except (ValueError, KeyboardInterrupt):
            pass

        curses.noecho()
        curses.curs_set(0)
        save_config(self.settings)

    def draw_thunder_text(self, intensity):
        """Draw thunder-themed text with shadow effect."""
        height, width = self.stdscr.getmaxyx()

        texts = [
            f" {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f" Thunderstorm Intensity: {intensity}%",
            " Nature's Power Unleashed",
        ]

        y = height - 3
        for text in texts:
            print_with_shadow(self.stdscr, y, 4, text, intensity)
            y += 1

    def process_input(self):
        """Process keyboard input."""
        self.stdscr.nodelay(True)
        try:
            key = self.stdscr.getch()
            if key in (ord('s'), ord('S')):
                self.show_settings()
                return False
            elif key in (ord('q'), ord('Q')):
                return True
        except:
            pass
        return False

    def update_lightning(self):
        """Update lightning bolts with random generation."""
        # Clear old bolts
        self.lightning_bolts = []

        # Generate new bolts based on intensity
        intensity = self.settings['intensity']
        bolt_chance = intensity / 100.0

        if random.random() < bolt_chance:
            num_bolts = max(1, intensity // 25)
            for _ in range(num_bolts):
                bolt = draw_lightning_bolt(self.stdscr, intensity)
                if bolt:
                    self.lightning_bolts.append(bolt)

    def draw_lightning(self):
        """Draw all active lightning bolts."""
        for bolt in self.lightning_bolts:
            for y, x, char in bolt:
                try:
                    color = random.randint(1, 3)
                    self.stdscr.addstr(y, x, char, curses.A_BOLD | curses.color_pair(color))
                except curses.error:
                    pass

    def flash_screen(self):
        """Create lightning flash effect."""
        if self.flash_active:
            self.flash_timer -= 1
            intensity = self.flash_intensity

            # Flash color changes
            colors = [
                (255, 255, 255),  # White
                (255, 255, 200),  # Yellow
                (200, 255, 255),  # Cyan
            ]
            color = colors[self.flash_timer % len(colors)]

            # Set background
            bg_color = f"\033[48;2;{color[0]};{color[1]};{color[2]}m"
            sys.stdout.write(bg_color)
            sys.stdout.flush()

            if self.flash_timer <= 0:
                self.flash_active = False
                sys.stdout.write("\033[0m")
                sys.stdout.flush()

    def run(self):
        """Main animation loop."""
        height, width = self.stdscr.getmaxyx()

        # Setup
        self.stdscr.nodelay(True)
        self.stdscr.timeout(100)

        while True:
            # Clear screen with thunder background
            bg_color = get_thunder_color()
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.clear()
            self.stdscr.attroff(curses.color_pair(6))

            # Process input
            if self.process_input():
                break

            # Update lightning
            self.update_lightning()

            # Draw lightning
            self.draw_lightning()

            # Draw thunder text with shadow
            self.draw_thunder_text(self.settings['intensity'])

            # Add title
            title = " THUNDERSTORM TERMINAL "
            try:
                self.stdscr.addstr(
                    0,
                    (width - len(title)) // 2,
                    title,
                    curses.A_BOLD | curses.color_pair(2)
                )
            except curses.error:
                pass

            # Show help
            try:
                help_text = " [S] Settings  [Q] Quit "
                self.stdscr.addstr(
                    height - 1,
                    (width - len(help_text)) // 2,
                    help_text,
                    curses.color_pair(3)
                )
            except curses.error:
                pass

            self.stdscr.refresh()

            # Random lightning flash trigger
            intensity = self.settings['intensity']
            flash_chance = intensity / 200.0

            if random.random() < flash_chance and not self.flash_active:
                self.flash_active = True
                self.flash_intensity = intensity / 100.0
                self.flash_timer = 3

                # Trigger thunder sound visual
                thunder_msgs = ["BOOM!", "CRACK!", "THUNDER!", "SKY TEAR!", "ELECTRIC!"]
                self.thunder_sound = random.choice(thunder_msgs)

            # Flash effect
            self.flash_screen()

            # Show thunder sound occasionally
            if self.thunder_sound and random.random() < 0.1:
                try:
                    y = height // 2
                    x = (width - len(self.thunder_sound)) // 2
                    self.stdscr.addstr(y, x, self.thunder_sound, curses.A_BOLD | curses.color_pair(1))
                    if random.random() < 0.5:
                        self.thunder_sound = ""
                except curses.error:
                    pass

            time.sleep(0.1)


def main(stdscr):
    """Main entry point."""
    animation = ThunderstormAnimation(stdscr)
    animation.run()


def main_wrapper():
    """Wrapper to handle curses initialization."""
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[0m")  # Reset colors
        os.system('clear')  # Clear screen


if __name__ == "__main__":
    main_wrapper()
