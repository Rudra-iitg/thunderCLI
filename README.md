# ⚡ Thunderstorm Terminal

A realistic thunderstorm animation for your terminal with random lightning bolts, thunder effects, and configurable intensity.

![Thunderstorm](https://img.shields.io/badge/Python-3.7+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## Features

- 🌩️ **Realistic Lightning Bolts** - Randomly generated ASCII lightning with branches
- 💥 **Thunder Effects** - Screen flashes and thunder messages with timing based on intensity
- 🎨 **Dynamic Shadows** - Text appears with lightning/shadow effects
- ⚙️ **Configurable Intensity** - Adjust lightning frequency, brightness, and thunder delay
- 🖥️ **Random Pattern** - No fixed patterns, each storm is unique
- 🎭 **Curses-Based** - Smooth animation using Python curses library

## Installation

### Requirements

- Python 3.7 or higher
- Unix/Linux/macOS terminal (works best with ANSI color support)

### Setup

```bash
# Clone or download the project
cd thunderstorm-terminal

# Make the script executable
chmod +x thunderstorm.py

# Run the animation
python3 thunderstorm.py
```

Or directly:

```bash
./thunderstorm.py
```

## Usage

### Starting the Animation

```bash
python3 thunderstorm.py
```

### Controls

| Key | Action |
|-----|--------|
| `s` | Open Settings menu |
| `q` | Quit animation |

### Settings Menu

Press `s` to access the settings menu and customize:

1. **Intensity** (0-100): Controls lightning brightness, size, and frequency
   - Lower values (0-30): Calm storm, occasional flashes
   - Medium values (30-70): Active storm with regular lightning
   - High values (70-100): Violent storm, near-constant lightning

2. **Frequency** (5-120 seconds): Controls delay between thunder events

3. **Reset**: Restore default settings

### Example Commands

```bash
# Run with default settings
python3 thunderstorm.py

# Run with custom settings (edit ~/.thunderstorm_config first)
python3 thunderstorm.py

# Run with screen clear after quit
python3 thunderstorm.py && clear
```

## Configuration

Settings are saved to `~/.thunderstorm_config` in JSON format:

```json
{
  "intensity": 50,
  "frequency": 30,
  "brightness": 80,
  "thunder_delay": 0.3
}
```

You can manually edit this file to set your preferred defaults.

## How It Works

### Lightning Generation

The animation creates lightning bolts using ASCII art with these characteristics:

- **Random Path**: Each bolt follows a unique zigzag pattern
- **Branching**: Higher intensity produces more branch occurrences
- **Color Variation**: Random white/yellow/cyan flashes
- **Shadow Effect**: Text appears with a trailing shadow

### Thunder Effects

- **Screen Flash**: Brief white/yellow/cyan background flash
- **Timing**: Based on the intensity setting
- **Sound Visual**: "BOOM!", "CRACK!", "THUNDER!" messages

## Troubleshooting

### Screen clears unexpectedly
- This is normal behavior for the animation. Use `clear` after quitting to reset.

### Colors don't appear correct
- Ensure your terminal supports ANSI colors and 256-color mode
- Try: `export TERM=xterm-256color`

### Script doesn't run
- Make sure Python 3 is installed: `python3 --version`
- Check file permissions: `chmod +x thunderstorm.py`

## Development

### Project Structure

```
thunderstorm-terminal/
├── thunderstorm.py     # Main animation script
├── thunderstorm.sh     # Bash version (alternative)
├── README.md           # This file
└── requirements.txt    # Python dependencies
```

### Customizing the Animation

Modify these values in `thunderstorm.py`:

```python
# Lightning bolt length range
length = random.randint(8, 15)

# Branch probability
if random.random() < 0.3:

# Number of color options
colors = [
    (255, 255, 255),  # White
    (255, 255, 200),  # Yellowish
    ...
]
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Acknowledgments

- Inspired by terminal weather effects
- Lightning algorithm based on recursive path generation
- ANSI color codes for cross-terminal compatibility

## Disclaimer

⚠️ This is a visual effect only. Do not use during actual thunderstorms for safety information.

---

*⚡ Make your terminal come alive with nature's power! ⚡*
