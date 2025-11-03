#!/usr/bin/env python3
"""
Packet Sniffing Attack Simulation

This script simulates a packet sniffing attack by capturing network traffic.
It demonstrates the vulnerability of unencrypted communications and can
be used to show how IPsec encryption prevents such attacks.

CYBERSECURITY NOTE:
This tool is for educational purposes to demonstrate:
1. How easy it is to intercept unencrypted traffic
2. The importance of encryption (IPsec/MACsec)
3. What attackers can see without encryption

Usage:
    sudo python3 packet_sniffer.py --interface eth0 --output unencrypted.pcap
    sudo python3 packet_sniffer.py --interface eth0 --output encrypted.pcap --filter "esp"
"""

import argparse
import sys
import signal
import time
from datetime import datetime
from scapy.all import sniff, wrpcap, IP, TCP, UDP, ICMP, Raw


class PacketSniffer:
    """Simulate packet sniffing attack for cybersecurity demonstration."""
    
    def __init__(self, interface, output_file, filter_expr=None, count=None, timeout=None):
        self.interface = interface
        self.output_file = output_file
        self.filter_expr = filter_expr
        self.count = count
        self.timeout = timeout
        self.packets = []
        self.stats = {
            'total': 0,
            'tcp': 0,
            'udp': 0,
            'icmp': 0,
            'encrypted': 0,
            'plaintext': 0
        }
        self.running = True
    
    def packet_handler(self, packet):
        """Process each captured packet."""
        self.stats['total'] += 1
        
        # Analyze packet type
        if IP in packet:
            ip_packet = packet[IP]
            
            # Check for TCP
            if TCP in packet:
                self.stats['tcp'] += 1
                self._analyze_tcp(packet)
            
            # Check for UDP
            elif UDP in packet:
                self.stats['udp'] += 1
                self._analyze_udp(packet)
            
            # Check for ICMP
            elif ICMP in packet:
                self.stats['icmp'] += 1
            
            # Check for ESP (IPsec encrypted)
            if packet.haslayer("ESP"):
                self.stats['encrypted'] += 1
                print(f"[ENCRYPTED] ESP packet from {ip_packet.src} to {ip_packet.dst}")
            elif Raw in packet:
                self.stats['plaintext'] += 1
                self._analyze_plaintext(packet)
        
        self.packets.append(packet)
        
        # Print packet summary
        if self.stats['total'] % 10 == 0:
            print(f"[*] Captured {self.stats['total']} packets... "
                  f"(Encrypted: {self.stats['encrypted']}, Plaintext: {self.stats['plaintext']})")
    
    def _analyze_tcp(self, packet):
        """Analyze TCP packets for sensitive data."""
        if Raw in packet:
            payload = packet[Raw].load
            # Look for common protocols
            try:
                data = payload[:100]  # First 100 bytes
                
                # HTTP detection
                if b'HTTP' in data or b'GET' in data or b'POST' in data:
                    print(f"[HTTP] Plaintext HTTP traffic detected!")
                    print(f"      {data[:50]}...")
                
                # FTP detection
                elif b'USER' in data or b'PASS' in data:
                    print(f"[FTP] Warning: FTP credentials in plaintext!")
                
                # SMTP detection
                elif b'MAIL FROM' in data or b'RCPT TO' in data:
                    print(f"[SMTP] Email traffic in plaintext!")
                
            except Exception:
                pass
    
    def _analyze_udp(self, packet):
        """Analyze UDP packets."""
        if Raw in packet:
            payload = packet[Raw].load
            # DNS detection
            if len(payload) > 12 and payload[2] & 0x80 == 0:  # DNS query
                print(f"[DNS] Plaintext DNS query detected")
    
    def _analyze_plaintext(self, packet):
        """Analyze plaintext data in packets."""
        if Raw in packet:
            try:
                payload = packet[Raw].load
                # Look for readable text
                if len(payload) > 4:
                    text = payload[:200].decode('utf-8', errors='ignore')
                    if text.isprintable() and len(text.strip()) > 10:
                        print(f"[PLAINTEXT] Readable data: {text[:50]}...")
            except Exception:
                pass
    
    def start_capture(self):
        """Start packet capture."""
        print("[*] Starting packet capture (Packet Sniffing Attack Simulation)")
        print(f"[*] Interface: {self.interface}")
        print(f"[*] Output file: {self.output_file}")
        print(f"[*] Filter: {self.filter_expr or 'None (capture all)'}")
        print(f"[*] Count limit: {self.count or 'None'}")
        print(f"[*] Timeout: {self.timeout or 'None'}")
        print("-" * 60)
        print("[*] Press Ctrl+C to stop capture")
        print("-" * 60)
        
        start_time = datetime.now()
        
        try:
            sniff(
                iface=self.interface,
                prn=self.packet_handler,
                filter=self.filter_expr,
                count=self.count,
                timeout=self.timeout,
                stop_filter=lambda x: not self.running
            )
        except KeyboardInterrupt:
            print("\n[*] Capture interrupted by user")
        except Exception as e:
            print(f"[-] Error during capture: {e}")
            sys.exit(1)
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Save packets
        if self.packets:
            print(f"\n[*] Saving {len(self.packets)} packets to {self.output_file}...")
            wrpcap(self.output_file, self.packets)
            print(f"[+] Packets saved successfully")
        else:
            print("[-] No packets captured")
        
        # Print statistics
        self._print_statistics(duration)
    
    def _print_statistics(self, duration):
        """Print capture statistics."""
        print("\n" + "=" * 60)
        print("CAPTURE STATISTICS")
        print("=" * 60)
        print(f"Total packets captured: {self.stats['total']}")
        print(f"Duration: {duration:.2f} seconds")
        print(f"Packets per second: {self.stats['total']/duration:.2f}" if duration > 0 else "N/A")
        print()
        print("Protocol Breakdown:")
        print(f"  TCP:  {self.stats['tcp']}")
        print(f"  UDP:  {self.stats['udp']}")
        print(f"  ICMP: {self.stats['icmp']}")
        print()
        print("Security Analysis:")
        print(f"  Encrypted (ESP/IPsec): {self.stats['encrypted']}")
        print(f"  Plaintext:             {self.stats['plaintext']}")
        if self.stats['total'] > 0:
            encryption_ratio = (self.stats['encrypted'] / self.stats['total']) * 100
            print(f"  Encryption ratio:      {encryption_ratio:.1f}%")
        print("=" * 60)
        
        # Security warning
        if self.stats['plaintext'] > 0:
            print("\n[!] SECURITY WARNING:")
            print("    Plaintext traffic detected! This data can be read by attackers.")
            print("    Use IPsec encryption to protect sensitive communications.")


def signal_handler(sig, frame):
    """Handle interrupt signal."""
    print("\n[*] Stopping capture...")
    sys.exit(0)


def main():
    parser = argparse.ArgumentParser(
        description="Packet Sniffing Attack Simulation for Cybersecurity Demo",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Capture all traffic:
    sudo python3 packet_sniffer.py --interface eth0 --output capture.pcap
  
  Capture for 30 seconds:
    sudo python3 packet_sniffer.py --interface eth0 --output capture.pcap --timeout 30
  
  Capture only HTTP traffic:
    sudo python3 packet_sniffer.py --interface eth0 --output http.pcap --filter "tcp port 80"
  
  Capture only encrypted traffic:
    sudo python3 packet_sniffer.py --interface eth0 --output encrypted.pcap --filter "esp"

CYBERSECURITY NOTE:
This tool demonstrates how easy it is to intercept network traffic.
Use it to show the importance of encryption (IPsec/MACsec).
        """
    )
    
    parser.add_argument(
        "--interface",
        "-i",
        required=True,
        help="Network interface to capture on (e.g., eth0, wlan0)"
    )
    
    parser.add_argument(
        "--output",
        "-o",
        required=True,
        help="Output pcap file path"
    )
    
    parser.add_argument(
        "--filter",
        "-f",
        help="BPF filter expression (e.g., 'tcp port 80', 'host 192.168.1.1')"
    )
    
    parser.add_argument(
        "--count",
        "-c",
        type=int,
        help="Stop after capturing N packets"
    )
    
    parser.add_argument(
        "--timeout",
        "-t",
        type=int,
        help="Stop after N seconds"
    )
    
    args = parser.parse_args()
    
    # Check for root privileges
    import os
    if os.geteuid() != 0:
        print("ERROR: This script requires root privileges (use sudo)")
        print("Packet capture requires elevated permissions")
        sys.exit(1)
    
    # Setup signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    # Create sniffer and start capture
    sniffer = PacketSniffer(
        interface=args.interface,
        output_file=args.output,
        filter_expr=args.filter,
        count=args.count,
        timeout=args.timeout
    )
    
    sniffer.start_capture()


if __name__ == "__main__":
    main()

