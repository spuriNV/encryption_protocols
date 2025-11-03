#!/usr/bin/env python3
"""
Capture Comparison Example

Demonstrates how to capture traffic before and after encryption
and compare the results.
"""

import sys
import time
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.ipsec_manager import IPsecManager
from scripts.wireshark_helper import WiresharkHelper


def capture_comparison_demo(interface="eth0", duration=30):
    """
    Full demonstration: Capture before encryption, enable IPsec,
    capture after encryption, and compare.
    """
    
    print("=" * 70)
    print("IPsec Encryption Comparison Demo")
    print("=" * 70)
    print(f"\nInterface: {interface}")
    print(f"Capture duration: {duration} seconds per phase")
    print("-" * 70)
    
    # Generate filenames
    before_file = f"demo_before_{int(time.time())}.pcap"
    after_file = f"demo_after_{int(time.time())}.pcap"
    
    # Phase 1: Capture without encryption
    print("\n[Phase 1] Capturing UNENCRYPTED traffic...")
    print(f"Output: {before_file}")
    print(f"Duration: {duration} seconds")
    print("\nTIP: In another terminal, generate traffic:")
    print("  python3 scripts/traffic_generator.py --target <IP> --type plaintext")
    print("\nPress Enter to start capture...")
    input()
    
    try:
        subprocess.run([
            "sudo", "python3", "scripts/packet_sniffer.py",
            "--interface", interface,
            "--output", before_file,
            "--timeout", str(duration)
        ], check=True)
    except KeyboardInterrupt:
        print("\n[*] Capture interrupted")
    except subprocess.CalledProcessError as e:
        print(f"[-] Capture failed: {e}")
        return False
    
    print(f"\n[+] Unencrypted capture saved to: {before_file}")
    
    # Phase 2: Setup IPsec
    print("\n[Phase 2] Setting up IPsec encryption...")
    print("-" * 70)
    
    manager = IPsecManager()
    success = manager.setup_connection("site-to-site")
    
    if not success:
        print("[-] IPsec setup failed - continuing anyway")
    
    time.sleep(2)
    
    # Phase 3: Capture with encryption
    print("\n[Phase 3] Capturing ENCRYPTED traffic...")
    print(f"Output: {after_file}")
    print(f"Duration: {duration} seconds")
    print("\nPress Enter to start capture...")
    input()
    
    try:
        subprocess.run([
            "sudo", "python3", "scripts/packet_sniffer.py",
            "--interface", interface,
            "--output", after_file,
            "--filter", "esp",
            "--timeout", str(duration)
        ], check=True)
    except KeyboardInterrupt:
        print("\n[*] Capture interrupted")
    except subprocess.CalledProcessError as e:
        print(f"[-] Capture failed: {e}")
        return False
    
    print(f"\n[+] Encrypted capture saved to: {after_file}")
    
    # Phase 4: Compare results
    print("\n[Phase 4] Comparing captures...")
    print("=" * 70)
    
    helper1 = WiresharkHelper(before_file)
    helper1.compare_with(after_file)
    
    print("\n" + "=" * 70)
    print("Comparison Complete!")
    print("=" * 70)
    print(f"\nFiles:")
    print(f"  Unencrypted: {before_file}")
    print(f"  Encrypted:   {after_file}")
    print("\nTo view in Wireshark:")
    print(f"  wireshark {before_file} {after_file}")
    
    return True


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Capture comparison demo")
    parser.add_argument("-i", "--interface", default="eth0", help="Network interface")
    parser.add_argument("-d", "--duration", type=int, default=30, help="Capture duration (seconds)")
    
    args = parser.parse_args()
    
    try:
        capture_comparison_demo(args.interface, args.duration)
    except KeyboardInterrupt:
        print("\n\n[*] Demo interrupted by user")
    except Exception as e:
        print(f"\n[-] Error: {e}")
        import traceback
        traceback.print_exc()

