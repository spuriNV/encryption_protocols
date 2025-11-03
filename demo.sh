#!/bin/bash
#
# IPsec Encryption Demo - Interactive Demonstration Script
#
# This script provides an interactive demonstration of the IPsec encryption demo

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if running as root for IPsec operations
check_root() {
    if [ "$EUID" -ne 0 ]; then 
        echo -e "${RED}ERROR: This operation requires root privileges${NC}"
        echo "Usage: sudo $0"
        return 1
    fi
    return 0
}

# Print section header
print_header() {
    echo ""
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
}

# Print menu
print_menu() {
    clear
    print_header "IPsec Encryption Demo - Main Menu"
    echo "1. Show IPsec status"
    echo "2. List configured connections"
    echo "3. Setup IPsec connection"
    echo "4. Teardown IPsec connection"
    echo "5. Start packet capture (attack simulation)"
    echo "6. Generate test traffic"
    echo "7. Analyze capture file"
    echo "8. Compare two capture files"
    echo "9. Run resilience test"
    echo "10. Full demonstration workflow"
    echo "0. Exit"
    echo ""
}

# Show IPsec status
show_status() {
    check_root || return
    print_header "IPsec Status"
    python3 scripts/ipsec_manager.py --action status
    echo ""
    read -p "Press Enter to continue..."
}

# List connections
list_connections() {
    check_root || return
    print_header "Configured IPsec Connections"
    python3 scripts/ipsec_manager.py --action list
    echo ""
    read -p "Press Enter to continue..."
}

# Setup connection
setup_connection() {
    check_root || return
    print_header "Setup IPsec Connection"
    echo "Available connections (from config):"
    echo "  - site-to-site"
    echo "  - roadwarrior"
    echo "  - high-security"
    echo ""
    read -p "Enter connection name: " conn_name
    if [ -z "$conn_name" ]; then
        conn_name="site-to-site"
    fi
    python3 scripts/ipsec_manager.py --action setup --conn "$conn_name"
    echo ""
    read -p "Press Enter to continue..."
}

# Teardown connection
teardown_connection() {
    check_root || return
    print_header "Teardown IPsec Connection"
    read -p "Enter connection name: " conn_name
    if [ -z "$conn_name" ]; then
        echo "No connection name provided"
        return
    fi
    python3 scripts/ipsec_manager.py --action teardown --conn "$conn_name"
    echo ""
    read -p "Press Enter to continue..."
}

# Packet capture
start_capture() {
    check_root || return
    print_header "Packet Sniffing Attack Simulation"
    echo "This simulates a packet sniffing attack"
    echo ""
    read -p "Network interface (e.g., eth0, wlan0): " interface
    if [ -z "$interface" ]; then
        interface="eth0"
    fi
    read -p "Output file (e.g., capture.pcap): " output
    if [ -z "$output" ]; then
        output="capture_$(date +%Y%m%d_%H%M%S).pcap"
    fi
    read -p "Duration in seconds (or press Enter for 60): " duration
    if [ -z "$duration" ]; then
        duration=60
    fi
    echo ""
    echo -e "${YELLOW}Starting capture for ${duration} seconds...${NC}"
    echo "Press Ctrl+C to stop early"
    echo ""
    python3 scripts/packet_sniffer.py \
        --interface "$interface" \
        --output "$output" \
        --timeout "$duration"
    echo ""
    echo -e "${GREEN}Capture saved to: $output${NC}"
    echo ""
    read -p "Press Enter to continue..."
}

# Generate traffic
generate_traffic() {
    print_header "Generate Test Traffic"
    read -p "Target IP address: " target
    if [ -z "$target" ]; then
        echo "No target IP provided"
        return
    fi
    echo "Traffic types: http, tcp, udp, plaintext"
    read -p "Traffic type (default: plaintext): " traffic_type
    if [ -z "$traffic_type" ]; then
        traffic_type="plaintext"
    fi
    read -p "Number of packets (default: 20): " count
    if [ -z "$count" ]; then
        count=20
    fi
    python3 scripts/traffic_generator.py \
        --target "$target" \
        --type "$traffic_type" \
        --count "$count"
    echo ""
    read -p "Press Enter to continue..."
}

# Analyze capture
analyze_capture() {
    print_header "Analyze Packet Capture"
    read -p "Pcap file path: " pcap_file
    if [ ! -f "$pcap_file" ]; then
        echo -e "${RED}File not found: $pcap_file${NC}"
        read -p "Press Enter to continue..."
        return
    fi
    read -p "Detailed analysis? (y/n, default: y): " detailed
    if [ "$detailed" != "n" ]; then
        python3 tools/analyze_capture.py --file "$pcap_file" --detailed
    else
        python3 tools/analyze_capture.py --file "$pcap_file"
    fi
    echo ""
    read -p "Press Enter to continue..."
}

# Compare captures
compare_captures() {
    print_header "Compare Two Packet Captures"
    read -p "First pcap file: " file1
    read -p "Second pcap file: " file2
    if [ ! -f "$file1" ] || [ ! -f "$file2" ]; then
        echo -e "${RED}One or both files not found${NC}"
        read -p "Press Enter to continue..."
        return
    fi
    python3 scripts/wireshark_helper.py --compare "$file1" "$file2"
    echo ""
    read -p "Press Enter to continue..."
}

# Resilience test
resilience_test() {
    check_root || return
    print_header "Threat Resilience Test"
    read -p "Connection name (default: site-to-site): " conn_name
    if [ -z "$conn_name" ]; then
        conn_name="site-to-site"
    fi
    read -p "Number of iterations (default: 5): " iterations
    if [ -z "$iterations" ]; then
        iterations=5
    fi
    read -p "Delay between cycles in seconds (default: 10): " delay
    if [ -z "$delay" ]; then
        delay=10
    fi
    python3 scripts/ipsec_manager.py \
        --action test \
        --conn "$conn_name" \
        --iterations "$iterations" \
        --delay "$delay"
    echo ""
    read -p "Press Enter to continue..."
}

# Full demonstration
full_demo() {
    check_root || return
    print_header "Full IPsec Encryption Demonstration"
    echo "This will demonstrate:"
    echo "1. Capturing unencrypted traffic"
    echo "2. Setting up IPsec encryption"
    echo "3. Capturing encrypted traffic"
    echo "4. Comparing the results"
    echo ""
    read -p "Continue? (y/n): " confirm
    if [ "$confirm" != "y" ]; then
        return
    fi
    
    # Step 1: Capture unencrypted
    print_header "Step 1: Capture Unencrypted Traffic"
    read -p "Network interface (e.g., eth0): " interface
    if [ -z "$interface" ]; then
        interface="eth0"
    fi
    unencrypted_file="demo_unencrypted_$(date +%Y%m%d_%H%M%S).pcap"
    echo "Starting capture (30 seconds)..."
    python3 scripts/packet_sniffer.py \
        --interface "$interface" \
        --output "$unencrypted_file" \
        --timeout 30 &
    CAPTURE_PID=$!
    
    # Generate traffic during capture
    read -p "Target IP for test traffic: " target
    if [ -n "$target" ]; then
        python3 scripts/traffic_generator.py \
            --target "$target" \
            --type plaintext \
            --count 20 &
        TRAFFIC_PID=$!
    fi
    
    wait $CAPTURE_PID 2>/dev/null || true
    if [ -n "$TRAFFIC_PID" ]; then
        wait $TRAFFIC_PID 2>/dev/null || true
    fi
    
    echo -e "${GREEN}Unencrypted capture saved to: $unencrypted_file${NC}"
    
    # Step 2: Setup IPsec
    print_header "Step 2: Setup IPsec Encryption"
    read -p "Connection name (default: site-to-site): " conn_name
    if [ -z "$conn_name" ]; then
        conn_name="site-to-site"
    fi
    python3 scripts/ipsec_manager.py --action setup --conn "$conn_name"
    sleep 2
    
    # Step 3: Capture encrypted
    print_header "Step 3: Capture Encrypted Traffic"
    encrypted_file="demo_encrypted_$(date +%Y%m%d_%H%M%S).pcap"
    echo "Starting capture (30 seconds)..."
    python3 scripts/packet_sniffer.py \
        --interface "$interface" \
        --output "$encrypted_file" \
        --filter "esp" \
        --timeout 30 &
    CAPTURE_PID=$!
    
    if [ -n "$target" ]; then
        python3 scripts/traffic_generator.py \
            --target "$target" \
            --type plaintext \
            --count 20 &
        TRAFFIC_PID=$!
    fi
    
    wait $CAPTURE_PID 2>/dev/null || true
    if [ -n "$TRAFFIC_PID" ]; then
        wait $TRAFFIC_PID 2>/dev/null || true
    fi
    
    echo -e "${GREEN}Encrypted capture saved to: $encrypted_file${NC}"
    
    # Step 4: Compare
    print_header "Step 4: Compare Results"
    python3 scripts/wireshark_helper.py --compare "$unencrypted_file" "$encrypted_file"
    
    echo ""
    echo -e "${GREEN}Demonstration complete!${NC}"
    echo "Unencrypted: $unencrypted_file"
    echo "Encrypted: $encrypted_file"
    echo ""
    read -p "Press Enter to continue..."
}

# Main loop
main() {
    while true; do
        print_menu
        read -p "Select option: " choice
        
        case $choice in
            1) show_status ;;
            2) list_connections ;;
            3) setup_connection ;;
            4) teardown_connection ;;
            5) start_capture ;;
            6) generate_traffic ;;
            7) analyze_capture ;;
            8) compare_captures ;;
            9) resilience_test ;;
            10) full_demo ;;
            0) 
                echo "Goodbye!"
                exit 0
                ;;
            *)
                echo -e "${RED}Invalid option${NC}"
                sleep 1
                ;;
        esac
    done
}

# Run main menu
main

