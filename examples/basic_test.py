#!/usr/bin/env python3
"""
Basic IPsec Test Example

Simple example demonstrating how to use the IPsec manager
to setup and teardown connections programmatically.
"""

import sys
import time
import subprocess
from pathlib import Path

# Add parent directory to path to import scripts
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.ipsec_manager import IPsecManager


def test_ipsec_connection(connection_name="site-to-site"):
    """Test IPsec connection setup and teardown."""
    
    print(f"[*] Testing IPsec connection: {connection_name}")
    print("-" * 60)
    
    manager = IPsecManager()
    
    # Test 1: List connections
    print("\n[Test 1] Listing connections...")
    manager.list_connections()
    time.sleep(1)
    
    # Test 2: Setup connection
    print(f"\n[Test 2] Setting up connection...")
    success = manager.setup_connection(connection_name)
    if not success:
        print("[-] Setup failed - connection may already exist or configuration issue")
        return False
    
    time.sleep(2)
    
    # Test 3: Check status
    print("\n[Test 3] Checking connection status...")
    manager.get_status()
    time.sleep(1)
    
    # Test 4: Keep connection up for a moment
    print(f"\n[Test 4] Keeping connection active for 5 seconds...")
    time.sleep(5)
    
    # Test 5: Teardown connection
    print(f"\n[Test 5] Tearing down connection...")
    success = manager.teardown_connection(connection_name)
    if not success:
        print("[-] Teardown failed")
        return False
    
    print("\n[+] All tests completed successfully!")
    return True


def test_resilience(connection_name="site-to-site", iterations=3):
    """Test connection resilience."""
    
    print(f"\n[*] Testing resilience: {iterations} iterations")
    print("-" * 60)
    
    manager = IPsecManager()
    manager.resilience_test(connection_name, iterations, delay=5)
    
    print("\n[+] Resilience test completed")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Basic IPsec test example")
    parser.add_argument("--conn", default="site-to-site", help="Connection name")
    parser.add_argument("--resilience", action="store_true", help="Run resilience test")
    parser.add_argument("--iterations", type=int, default=3, help="Resilience test iterations")
    
    args = parser.parse_args()
    
    if args.resilience:
        test_resilience(args.conn, args.iterations)
    else:
        test_ipsec_connection(args.conn)

