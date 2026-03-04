#!/bin/bash
# Thunderstorm Terminal Animation
# Realistic random lightning and thunder effects with configurable intensity

# Default settings
DEFAULT_INTENSITY=50
DEFAULT_FREQUENCY=30
CONFIG_FILE="$HOME/.thunderstorm_config"

# ANSI color codes
RESET="\033[0m"
BOLD="\033[1m"
DIM="\033[2m"
UNDERLINE="\033[4m"

# Load configuration
load_config() {
    if [[ -f "$CONFIG_FILE" ]]; then
        source "$CONFIG_FILE"
    else
        INTENSITY=${DEFAULT_INTENSITY}
        FREQUENCY=${DEFAULT_FREQUENCY}
        save_config
    fi
}

# Save configuration
save_config() {
    cat > "$CONFIG_FILE" << EOF
INTENSITY=${INTENSITY:-$DEFAULT_INTENSITY}
FREQUENCY=${FREQUENCY:-$DEFAULT_FREQUENCY}
EOF
}

# Show settings menu
show_settings() {
    echo -e "${BOLD}=== Thunderstorm Settings ===${RESET}"
    echo ""
    echo "  Current Intensity: $INTENSITY (0-100)"
    echo "  Current Frequency: $FREQUENCY seconds between thunder"
    echo ""
    echo "  Intensity controls:"
    echo "    - Lightning brightness and size"
    echo "    - Flash frequency"
    echo "    - Number of simultaneous bolts"
    echo ""
    echo "  1. Change Intensity"
    echo "  2. Change Frequency"
    echo "  3. Reset to Default"
    echo "  4. Back to Animation"
    echo ""
    read -p "  Choose an option (1-4): " choice

    case $choice in
        1)
            read -p "  Enter intensity (0-100): " new_intensity
            if [[ "$new_intensity" =~ ^[0-9]+$ ]] && [ "$new_intensity" -ge 0 ] && [ "$new_intensity" -le 100 ]; then
                INTENSITY=$new_intensity
                save_config
                echo "  Intensity set to $INTENSITY"
            else
                echo "  Invalid intensity. Using current value."
            fi
            ;;
        2)
            read -p "  Enter frequency in seconds (5-120): " new_frequency
            if [[ "$new_frequency" =~ ^[0-9]+$ ]] && [ "$new_frequency" -ge 5 ] && [ "$new_frequency" -le 120 ]; then
                FREQUENCY=$new_frequency
                save_config
                echo "  Frequency set to $FREQUENCY seconds"
            else
                echo "  Invalid frequency. Using current value."
            fi
            ;;
        3)
            INTENSITY=$DEFAULT_INTENSITY
            FREQUENCY=$DEFAULT_FREQUENCY
            save_config
            echo "  Settings reset to default"
            ;;
        4)
            return
            ;;
        *)
            echo "  Invalid option"
            ;;
    esac
    echo ""
    read -p "  Press Enter to continue..."
    clear
    show_settings
}

# Color cycling for lightning
declare -a LIGHTNING_COLORS=(
    "\033[38;5;255m"  # Bright White
    "\033[38;5;226m"  # Yellow
    "\033[38;5;45m"   # Electric Blue
    "\033[38;5;195m"  # Cyan-White
    "\033[38;5;201m"  # Pinkish White
)

# Background colors for thunder effect
declare -a THUNDER_BG=(
    "\033[48;5;0m"    # Black
    "\033[48;5;17m"   # Dark Blue
    "\033[48;5;52m"   # Dark Red
    "\033[48;5;53m"   # Dark Magenta
)

# Randomize background color
random_bg() {
    local bg=${THUNDER_BG[$RANDOM % ${#THUNDER_BG[@]}]}
    echo -ne "$bg"
}

# Randomize lightning color
random_lightning_color() {
    local color=${LIGHTNING_COLORS[$RANDOM % ${#LIGHTNING_COLORS[@]}]}
    echo -ne "$color"
}

# Calculate delay based on intensity
calculate_delay() {
    local base_ms=$((FREQUENCY * 500000))
    local reduction=$((base_ms * INTENSITY / 100))
    echo $((base_ms - reduction + 100000))
}

# Generate ASCII lightning bolt
draw_lightning_bolt() {
    local start_y=$((RANDOM % 5 + 2))
    local start_x=$((RANDOM % 10 + 5))
    local height=$((RANDOM % 10 + 8))
    local color=$(random_lightning_color)
    local intensity_mult=$((INTENSITY / 20 + 1))

    # Draw zigzag lightning
    local x=$start_x
    for ((y = start_y; y < start_y + height; y++)); do
        for ((b = 0; b < intensity_mult; b++)); do
            local offset=$((RANDOM % 5 - 2))
            local bx=$((x + offset))
            if [ $bx -gt 0 ] && [ $bx -lt 70 ]; then
                printf "\033[${y};${bx}H${color}|" 2>/dev/null
            fi
        done
        x=$((x + RANDOM % 5 - 2))
    done

    # Draw branches
    local num_branches=$((RANDOM % (INTENSITY / 15 + 1)))
    for ((b = 0; b < num_branches; b++)); do
        local branch_y=$((start_y + RANDOM % height))
        local branch_len=$((RANDOM % 4 + 1))
        local branch_x=$((x + RANDOM % 3))
        for ((l = 0; l < branch_len; l++)); do
            printf "\033[${branch_y};${branch_x}H${color}-" 2>/dev/null
            branch_x=$((branch_x + 1))
        done
    done
}

# Flash the screen white briefly
screen_flash() {
    local flash_type=$((RANDOM % 3))
    case $flash_type in
        0)
            echo -ne "\033[48;5;255m"  # White background
            ;;
        1)
            echo -ne "\033[38;5;255m"  # White foreground
            ;;
        2)
            echo -ne "\033[38;5;226m"  # Yellow
            ;;
    esac
}

# Main animation loop
main() {
    load_config

    echo -e "\033[?25l"  # Hide cursor
    trap 'echo -e "\033[?25h\033[0m"; clear; exit 0' SIGINT SIGTERM

    local flash_counter=0

    while true; do
        # 10% chance per loop to show settings prompt via keyboard
        if [ $((RANDOM % 10)) -eq 0 ]; then
            if read -t 0.01 -n 1 input 2>/dev/null; then
                case $input in
                    's'|'S')
                        echo -e "\033[?25h"
                        show_settings
                        echo -e "\033[?25l"
                        ;;
                    'q'|'Q')
                        echo -e "\033[?25h\033[0m"
                        clear
                        exit 0
                        ;;
                esac
            fi
        fi

        # Random background
        random_bg
        clear

        # Determine if we should have lightning
        local should_flash=$((RANDOM % 100))
        local flash_threshold=$((100 - INTENSITY))

        if [ $should_flash -lt $flash_threshold ]; then
            # Lightning flash
            screen_flash
            clear

            # Draw multiple lightning bolts based on intensity
            local num_bolts=$((INTENSITY / 15 + 1))
            for ((i = 0; i < num_bolts; i++)); do
                if [ $((RANDOM % 2)) -eq 0 ]; then
                    draw_lightning_bolt
                fi
            done

            # Thunder message
            local thunder_msgs=(
                "BOOM! ⚡⚡⚡"
                "CRACK! ⚡"
                "THUNDER! ⚡⚡"
                "LIGHTNING! ⚡⚡⚡⚡"
                "SKY TEAR! ⚡"
                "ELECTRIC! ⚡⚡⚡"
            )
            local msg=${thunder_msgs[$RANDOM % ${#thunder_msgs[@]}]}
            local msg_color=$(random_lightning_color)

            # Center the message
            printf "\033[12;30H${msg_color}${BOLD}${msg}${RESET}\n"

            # Thunder shadow effect - multiple layers
            sleep 0.05
            clear
            random_bg
            printf "\033[12;30H${msg_color}${msg}${RESET}\n"

            sleep 0.1
        fi

        # Info line
        local info_color="\033[38;5;240m"
        printf "\033[24;2H${info_color}Intensity: $INTENSITY | Frequency: ${FREQUENCY}s | 's' Settings | 'q' Quit${RESET}"

        # Wait based on intensity and frequency
        local delay_ms=$(calculate_delay)
        sleep 0.2
    done
}

# Start main
main "$@"
