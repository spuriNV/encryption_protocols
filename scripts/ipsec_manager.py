#!/usr/bin/env python3
"""
IPsec Tunnel Management Script

This script automates IPsec tunnel setup, teardown, and management
for cybersecurity demonstration and threat resilience testing.

Usage:
    sudo python3 ipsec_manager.py --action setup --conn site-to-site
    sudo python3 ipsec_manager.py --action teardown --conn site-to-site
    sudo python3 ipsec_manager.py --action status
    sudo python3 ipsec_manager.py --action restart --conn site-to-site
"""

import argparse
import subprocess
import sys
import time
import os
from pathlib import Path


class IPsecManager:
    """Manage IPsec tunnels and connections."""
    
    def __init__(self):
        self.ipsec_cmd = "ipsec"
        self._check_privileges()
        self._check_ipsec_installed()
    
    def _check_privileges(self):
        """Verify script is running with root privileges."""
        if os.geteuid() != 0:
            print("ERROR: This script requires root privileges (use sudo)")
            sys.exit(1)
    
    def _check_ipsec_installed(self):
        """Verify StrongSwan/IPsec is installed."""
        try:
            subprocess.run(
                [self.ipsec_cmd, "version"],
                check=True,
                capture_output=True,
                text=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("ERROR: StrongSwan/IPsec not installed or not in PATH")
            print("Install with: sudo apt-get install strongswan")
            sys.exit(1)
    
    def setup_connection(self, connection_name):
        """Setup and start an IPsec connection."""
        print(f"[+] Setting up IPsec connection: {connection_name}")
        
        # Reload configuration
        self._reload_config()
        time.sleep(1)
        
        # Start the connection
        try:
            result = subprocess.run(
                [self.ipsec_cmd, "up", connection_name],
                check=True,
                capture_output=True,
                text=True
            )
            print(f"[+] Connection '{connection_name}' established successfully")
            print(result.stdout)
            return True
        except subprocess.CalledProcessError as e:
            print(f"[-] Failed to setup connection '{connection_name}'")
            print(f"Error: {e.stderr}")
            return False
    
    def teardown_connection(self, connection_name):
        """Teardown an IPsec connection."""
        print(f"[+] Tearing down IPsec connection: {connection_name}")
        
        try:
            result = subprocess.run(
                [self.ipsec_cmd, "down", connection_name],
                check=True,
                capture_output=True,
                text=True
            )
            print(f"[+] Connection '{connection_name}' torn down successfully")
            print(result.stdout)
            return True
        except subprocess.CalledProcessError as e:
            print(f"[-] Failed to teardown connection '{connection_name}'")
            print(f"Error: {e.stderr}")
            return False
    
    def restart_connection(self, connection_name):
        """Restart an IPsec connection (teardown then setup)."""
        print(f"[+] Restarting IPsec connection: {connection_name}")
        self.teardown_connection(connection_name)
        time.sleep(2)
        return self.setup_connection(connection_name)
    
    def get_status(self):
        """Get status of all IPsec connections."""
        print("[+] IPsec Connection Status:")
        print("-" * 60)
        
        try:
            result = subprocess.run(
                [self.ipsec_cmd, "status"],
                check=True,
                capture_output=True,
                text=True
            )
            print(result.stdout)
            
            # Also show connection list
            result = subprocess.run(
                [self.ipsec_cmd, "statusall"],
                check=True,
                capture_output=True,
                text=True
            )
            print("\n[+] Detailed Status:")
            print("-" * 60)
            print(result.stdout)
            return True
        except subprocess.CalledProcessError as e:
            print(f"[-] Failed to get status")
            print(f"Error: {e.stderr}")
            return False
    
    def list_connections(self):
        """List all configured connections."""
        print("[+] Available IPsec Connections:")
        print("-" * 60)
        
        try:
            result = subprocess.run(
                [self.ipsec_cmd, "listall"],
                check=True,
                capture_output=True,
                text=True
            )
            print(result.stdout)
            return True
        except subprocess.CalledProcessError as e:
            print(f"[-] Failed to list connections")
            print(f"Error: {e.stderr}")
            return False
    
    def _reload_config(self):
        """Reload IPsec configuration."""
        try:
            subprocess.run(
                [self.ipsec_cmd, "rereadsecrets"],
                check=True,
                capture_output=True
            )
            subprocess.run(
                [self.ipsec_cmd, "reload"],
                check=True,
                capture_output=True
            )
        except subprocess.CalledProcessError:
            pass  # Ignore errors for reload
    
    def resilience_test(self, connection_name, iterations=5, delay=10):
        """
        Perform threat resilience testing by repeatedly
        setting up and tearing down connections.
        
        This simulates network disruptions and tests recovery.
        """
        print(f"[+] Starting resilience test for '{connection_name}'")
        print(f"    Iterations: {iterations}")
        print(f"    Delay between cycles: {delay}s")
        print("-" * 60)
        
        successful = 0
        failed = 0
        
        for i in range(iterations):
            print(f"\n[+] Iteration {i+1}/{iterations}")
            
            # Setup
            if self.setup_connection(connection_name):
                successful += 1
                time.sleep(delay)
                
                # Verify still up
                status_result = subprocess.run(
                    [self.ipsec_cmd, "status", connection_name],
                    capture_output=True,
                    text=True
                )
                
                # Teardown
                self.teardown_connection(connection_name)
                time.sleep(2)
            else:
                failed += 1
                time.sleep(2)
        
        print("\n[+] Resilience Test Results:")
        print(f"    Successful: {successful}/{iterations}")
        print(f"    Failed: {failed}/{iterations}")
        print(f"    Success Rate: {(successful/iterations)*100:.1f}%")


def main():
    parser = argparse.ArgumentParser(
        description="IPsec Tunnel Management for Cybersecurity Demo",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Setup connection:
    sudo python3 ipsec_manager.py --action setup --conn site-to-site
  
  Teardown connection:
    sudo python3 ipsec_manager.py --action teardown --conn site-to-site
  
  Check status:
    sudo python3 ipsec_manager.py --action status
  
  Resilience test:
    sudo python3 ipsec_manager.py --action test --conn site-to-site --iterations 10
        """
    )
    
    parser.add_argument(
        "--action",
        required=True,
        choices=["setup", "teardown", "restart", "status", "list", "test"],
        help="Action to perform"
    )
    
    parser.add_argument(
        "--conn",
        dest="connection",
        help="IPsec connection name"
    )
    
    parser.add_argument(
        "--iterations",
        type=int,
        default=5,
        help="Number of iterations for resilience test (default: 5)"
    )
    
    parser.add_argument(
        "--delay",
        type=int,
        default=10,
        help="Delay between resilience test cycles in seconds (default: 10)"
    )
    
    args = parser.parse_args()
    
    manager = IPsecManager()
    
    if args.action == "setup":
        if not args.connection:
            print("ERROR: --conn required for setup action")
            sys.exit(1)
        success = manager.setup_connection(args.connection)
        sys.exit(0 if success else 1)
    
    elif args.action == "teardown":
        if not args.connection:
            print("ERROR: --conn required for teardown action")
            sys.exit(1)
        success = manager.teardown_connection(args.connection)
        sys.exit(0 if success else 1)
    
    elif args.action == "restart":
        if not args.connection:
            print("ERROR: --conn required for restart action")
            sys.exit(1)
        success = manager.restart_connection(args.connection)
        sys.exit(0 if success else 1)
    
    elif args.action == "status":
        manager.get_status()
        sys.exit(0)
    
    elif args.action == "list":
        manager.list_connections()
        sys.exit(0)
    
    elif args.action == "test":
        if not args.connection:
            print("ERROR: --conn required for test action")
            sys.exit(1)
        manager.resilience_test(args.connection, args.iterations, args.delay)
        sys.exit(0)


if __name__ == "__main__":
    main()

