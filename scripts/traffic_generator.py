#!/usr/bin/env python3
"""
Traffic Generator for IPsec Testing

This script generates test traffic to demonstrate encryption
effectiveness and for testing IPsec tunnels.

Usage:
    python3 traffic_generator.py --target 192.168.1.100 --type http
    python3 traffic_generator.py --target 192.168.1.100 --type tcp --port 8080 --count 100
"""

import argparse
import socket
import time
import sys
from datetime import datetime


class TrafficGenerator:
    """Generate test traffic for IPsec encryption demonstration."""
    
    def __init__(self, target_ip, target_port=80, traffic_type='http'):
        self.target_ip = target_ip
        self.target_port = target_port
        self.traffic_type = traffic_type
        self.packets_sent = 0
    
    def generate_http_traffic(self, count=10, delay=1):
        """Generate HTTP GET requests."""
        print(f"[*] Generating HTTP traffic to {self.target_ip}:{self.target_port}")
        print(f"[*] Sending {count} HTTP requests")
        print("-" * 60)
        
        for i in range(count):
            try:
                # Create socket connection
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                
                # Connect
                sock.connect((self.target_ip, self.target_port))
                
                # Send HTTP GET request
                http_request = f"GET /test/page/{i} HTTP/1.1\r\n"
                http_request += f"Host: {self.target_ip}\r\n"
                http_request += f"User-Agent: IPsec-Test-Traffic-Generator\r\n"
                http_request += f"Connection: close\r\n"
                http_request += f"\r\n"
                
                sock.send(http_request.encode())
                
                # Receive response (or at least try)
                try:
                    response = sock.recv(4096)
                    print(f"[{i+1}] HTTP request sent, received {len(response)} bytes")
                except socket.timeout:
                    print(f"[{i+1}] HTTP request sent (no response)")
                
                sock.close()
                self.packets_sent += 1
                
                time.sleep(delay)
            
            except ConnectionRefusedError:
                print(f"[{i+1}] Connection refused - target may not be listening")
                time.sleep(delay)
            except Exception as e:
                print(f"[{i+1}] Error: {e}")
                time.sleep(delay)
        
        print(f"\n[+] Generated {self.packets_sent} HTTP requests")
    
    def generate_tcp_traffic(self, count=10, delay=1, message_size=1024):
        """Generate generic TCP traffic."""
        print(f"[*] Generating TCP traffic to {self.target_ip}:{self.target_port}")
        print(f"[*] Sending {count} TCP packets")
        print("-" * 60)
        
        test_message = b"X" * message_size  # Test data
        
        for i in range(count):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                sock.connect((self.target_ip, self.target_port))
                
                sock.send(test_message)
                print(f"[{i+1}] Sent {len(test_message)} bytes via TCP")
                
                try:
                    response = sock.recv(4096)
                    print(f"      Received {len(response)} bytes in response")
                except socket.timeout:
                    pass
                
                sock.close()
                self.packets_sent += 1
                
                time.sleep(delay)
            
            except ConnectionRefusedError:
                print(f"[{i+1}] Connection refused")
                time.sleep(delay)
            except Exception as e:
                print(f"[{i+1}] Error: {e}")
                time.sleep(delay)
        
        print(f"\n[+] Generated {self.packets_sent} TCP connections")
    
    def generate_udp_traffic(self, count=10, delay=1, message_size=512):
        """Generate UDP traffic."""
        print(f"[*] Generating UDP traffic to {self.target_ip}:{self.target_port}")
        print(f"[*] Sending {count} UDP packets")
        print("-" * 60)
        
        test_message = b"Y" * message_size  # Test data
        
        for i in range(count):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.sendto(test_message, (self.target_ip, self.target_port))
                print(f"[{i+1}] Sent {len(test_message)} bytes via UDP")
                
                self.packets_sent += 1
                time.sleep(delay)
            
            except Exception as e:
                print(f"[{i+1}] Error: {e}")
                time.sleep(delay)
        
        print(f"\n[+] Generated {self.packets_sent} UDP packets")
    
    def generate_plaintext_data(self, count=10, delay=1):
        """Generate traffic containing sensitive plaintext data."""
        print(f"[*] Generating plaintext sensitive data traffic")
        print(f"[*] This simulates unencrypted sensitive communications")
        print("-" * 60)
        
        sensitive_data = [
            "USERNAME: admin",
            "PASSWORD: secret123",
            "Credit Card: 4532-1234-5678-9010",
            "SSN: 123-45-6789",
            "API Key: sk_live_1234567890abcdef",
            "Database Connection: mysql://user:pass@host:3306/db",
            "Email: user@example.com",
            "Phone: +1-555-123-4567",
            "Bank Account: 123456789",
            "Session Token: abc123xyz789"
        ]
        
        for i, data in enumerate(sensitive_data[:count]):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                sock.connect((self.target_ip, self.target_port))
                
                message = f"SENSITIVE_DATA: {data}\n".encode()
                sock.send(message)
                print(f"[{i+1}] Sent sensitive data: {data[:50]}...")
                
                sock.close()
                self.packets_sent += 1
                time.sleep(delay)
            
            except Exception as e:
                print(f"[{i+1}] Error: {e}")
                time.sleep(delay)
        
        print(f"\n[+] Generated {self.packets_sent} packets with sensitive data")
        print("[!] WARNING: This data would be visible to packet sniffers!")
        print("[!] Use IPsec encryption to protect this traffic.")


def main():
    parser = argparse.ArgumentParser(
        description="Generate test traffic for IPsec encryption demonstration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Generate HTTP traffic:
    python3 traffic_generator.py --target 192.168.1.100 --type http --count 20
  
  Generate TCP traffic:
    python3 traffic_generator.py --target 192.168.1.100 --type tcp --port 8080 --count 50
  
  Generate sensitive plaintext data:
    python3 traffic_generator.py --target 192.168.1.100 --type plaintext --count 10

Note: This tool generates unencrypted traffic for demonstration purposes.
Use it alongside packet_sniffer.py to show the importance of encryption.
        """
    )
    
    parser.add_argument(
        "--target",
        "-t",
        required=True,
        help="Target IP address"
    )
    
    parser.add_argument(
        "--port",
        "-p",
        type=int,
        default=80,
        help="Target port (default: 80)"
    )
    
    parser.add_argument(
        "--type",
        "-T",
        choices=["http", "tcp", "udp", "plaintext"],
        default="http",
        help="Traffic type (default: http)"
    )
    
    parser.add_argument(
        "--count",
        "-c",
        type=int,
        default=10,
        help="Number of packets/requests to send (default: 10)"
    )
    
    parser.add_argument(
        "--delay",
        "-d",
        type=float,
        default=1.0,
        help="Delay between packets in seconds (default: 1.0)"
    )
    
    parser.add_argument(
        "--size",
        "-s",
        type=int,
        default=1024,
        help="Message size in bytes for TCP/UDP (default: 1024)"
    )
    
    args = parser.parse_args()
    
    generator = TrafficGenerator(
        target_ip=args.target,
        target_port=args.port,
        traffic_type=args.type
    )
    
    start_time = datetime.now()
    
    if args.type == "http":
        generator.generate_http_traffic(args.count, args.delay)
    elif args.type == "tcp":
        generator.generate_tcp_traffic(args.count, args.delay, args.size)
    elif args.type == "udp":
        generator.generate_udp_traffic(args.count, args.delay, args.size)
    elif args.type == "plaintext":
        generator.generate_plaintext_data(args.count, args.delay)
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print(f"\n[+] Traffic generation completed in {duration:.2f} seconds")
    print(f"[+] Total packets sent: {generator.packets_sent}")


if __name__ == "__main__":
    main()

