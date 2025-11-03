#!/usr/bin/env python3
"""
Wireshark Helper Script

Utilities for analyzing packet captures and comparing
encrypted vs unencrypted traffic.

Usage:
    python3 wireshark_helper.py --compare unencrypted.pcap encrypted.pcap
    python3 wireshark_helper.py --analyze capture.pcap --report report.txt
"""

import argparse
import sys
from scapy.all import rdpcap, IP, TCP, UDP, ESP, Raw
from collections import defaultdict


class WiresharkHelper:
    """Helper utilities for Wireshark/pcap analysis."""
    
    def __init__(self, pcap_file):
        self.pcap_file = pcap_file
        self.packets = None
    
    def load_packets(self):
        """Load packets from pcap file."""
        try:
            print(f"[*] Loading packets from {self.pcap_file}...")
            self.packets = rdpcap(self.pcap_file)
            print(f"[+] Loaded {len(self.packets)} packets")
            return True
        except Exception as e:
            print(f"[-] Error loading pcap file: {e}")
            return False
    
    def analyze_traffic(self):
        """Analyze traffic patterns and security."""
        if not self.packets:
            if not self.load_packets():
                return None
        
        stats = {
            'total': len(self.packets),
            'tcp': 0,
            'udp': 0,
            'icmp': 0,
            'encrypted': 0,
            'plaintext': 0,
            'protocols': defaultdict(int),
            'top_sources': defaultdict(int),
            'top_destinations': defaultdict(int),
            'sensitive_data': []
        }
        
        for packet in self.packets:
            # Protocol analysis
            if IP in packet:
                ip_packet = packet[IP]
                stats['top_sources'][ip_packet.src] += 1
                stats['top_destinations'][ip_packet.dst] += 1
                
                # Check encryption
                if ESP in packet:
                    stats['encrypted'] += 1
                elif Raw in packet:
                    stats['plaintext'] += 1
                    # Look for sensitive data
                    payload = packet[Raw].load
                    stats['sensitive_data'].extend(self._find_sensitive_data(payload))
                
                # Protocol breakdown
                if TCP in packet:
                    stats['tcp'] += 1
                    stats['protocols']['TCP'] += 1
                elif UDP in packet:
                    stats['udp'] += 1
                    stats['protocols']['UDP'] += 1
                elif packet.haslayer("ICMP"):
                    stats['icmp'] += 1
                    stats['protocols']['ICMP'] += 1
        
        return stats
    
    def _find_sensitive_data(self, payload):
        """Look for sensitive patterns in payload."""
        sensitive = []
        keywords = [
            b'password', b'PASSWORD', b'passwd', b'PASSWD',
            b'username', b'USERNAME', b'user', b'USER',
            b'credit', b'Credit', b'card', b'Card',
            b'SSN', b'ssn', b'social',
            b'API', b'api', b'key', b'KEY',
            b'token', b'TOKEN', b'secret', b'SECRET',
            b'account', b'Account', b'bank',
            b'email', b'Email', b'@',
        ]
        
        for keyword in keywords:
            if keyword in payload:
                # Extract context around keyword
                idx = payload.find(keyword)
                start = max(0, idx - 20)
                end = min(len(payload), idx + 50)
                context = payload[start:end]
                try:
                    text = context.decode('utf-8', errors='ignore')
                    sensitive.append(f"Found '{keyword.decode()}' in: {text}")
                except:
                    sensitive.append(f"Found '{keyword.decode()}' in binary data")
        
        return sensitive
    
    def print_analysis(self):
        """Print traffic analysis."""
        stats = self.analyze_traffic()
        if not stats:
            return
        
        print("\n" + "=" * 60)
        print(f"TRAFFIC ANALYSIS: {self.pcap_file}")
        print("=" * 60)
        
        print(f"\nTotal Packets: {stats['total']}")
        
        print(f"\nProtocol Breakdown:")
        for protocol, count in sorted(stats['protocols'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {protocol}: {count}")
        
        print(f"\nSecurity Analysis:")
        print(f"  Encrypted (ESP/IPsec): {stats['encrypted']}")
        print(f"  Plaintext:             {stats['plaintext']}")
        if stats['total'] > 0:
            encryption_ratio = (stats['encrypted'] / stats['total']) * 100
            print(f"  Encryption Ratio:      {encryption_ratio:.1f}%")
        
        if stats['plaintext'] > 0:
            print(f"\n[!] SECURITY WARNING:")
            print(f"    {stats['plaintext']} plaintext packets detected!")
            if stats['sensitive_data']:
                print(f"    {len(stats['sensitive_data'])} instances of sensitive data found:")
                for item in stats['sensitive_data'][:10]:  # Show first 10
                    print(f"      - {item}")
        
        print(f"\nTop Sources:")
        for src, count in sorted(stats['top_sources'].items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  {src}: {count} packets")
        
        print(f"\nTop Destinations:")
        for dst, count in sorted(stats['top_destinations'].items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  {dst}: {count} packets")
        
        print("=" * 60)
    
    def compare_with(self, other_file):
        """Compare this pcap with another."""
        print(f"\n[*] Comparing {self.pcap_file} with {other_file}")
        
        self_stats = self.analyze_traffic()
        if not self_stats:
            return
        
        other_helper = WiresharkHelper(other_file)
        other_stats = other_helper.analyze_traffic()
        if not other_stats:
            return
        
        print("\n" + "=" * 60)
        print("TRAFFIC COMPARISON")
        print("=" * 60)
        
        print(f"\nFile 1: {self.pcap_file}")
        print(f"  Total packets: {self_stats['total']}")
        print(f"  Encrypted: {self_stats['encrypted']} ({self_stats['encrypted']/self_stats['total']*100:.1f}%)" if self_stats['total'] > 0 else "  Encrypted: 0")
        print(f"  Plaintext: {self_stats['plaintext']} ({self_stats['plaintext']/self_stats['total']*100:.1f}%)" if self_stats['total'] > 0 else "  Plaintext: 0")
        
        print(f"\nFile 2: {other_file}")
        print(f"  Total packets: {other_stats['total']}")
        print(f"  Encrypted: {other_stats['encrypted']} ({other_stats['encrypted']/other_stats['total']*100:.1f}%)" if other_stats['total'] > 0 else "  Encrypted: 0")
        print(f"  Plaintext: {other_stats['plaintext']} ({other_stats['plaintext']/other_stats['total']*100:.1f}%)" if other_stats['total'] > 0 else "  Plaintext: 0")
        
        if self_stats['sensitive_data'] or other_stats['sensitive_data']:
            print(f"\n[!] SECURITY ANALYSIS:")
            print(f"  File 1 sensitive data instances: {len(self_stats['sensitive_data'])}")
            print(f"  File 2 sensitive data instances: {len(other_stats['sensitive_data'])}")
            print(f"\n  Conclusion:")
            if len(self_stats['sensitive_data']) > len(other_stats['sensitive_data']):
                print(f"    File 1 has more exposed sensitive data!")
                print(f"    Encryption in File 2 is protecting communications.")
            elif len(other_stats['sensitive_data']) > len(self_stats['sensitive_data']):
                print(f"    File 2 has more exposed sensitive data!")
                print(f"    Encryption in File 1 is protecting communications.")
            else:
                print(f"    Similar exposure levels.")
        
        print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Wireshark helper utilities for pcap analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Analyze a pcap file:
    python3 wireshark_helper.py --analyze capture.pcap
  
  Compare two captures:
    python3 wireshark_helper.py --compare unencrypted.pcap encrypted.pcap
  
  Generate report:
    python3 wireshark_helper.py --analyze capture.pcap --report report.txt
        """
    )
    
    parser.add_argument(
        "--analyze",
        "-a",
        help="Analyze a pcap file"
    )
    
    parser.add_argument(
        "--compare",
        nargs=2,
        metavar=("FILE1", "FILE2"),
        help="Compare two pcap files"
    )
    
    parser.add_argument(
        "--report",
        "-r",
        help="Output report to file"
    )
    
    args = parser.parse_args()
    
    if args.compare:
        helper1 = WiresharkHelper(args.compare[0])
        helper1.compare_with(args.compare[1])
    
    elif args.analyze:
        helper = WiresharkHelper(args.analyze)
        if args.report:
            # Redirect output to file
            with open(args.report, 'w') as f:
                import sys
                original_stdout = sys.stdout
                sys.stdout = f
                helper.print_analysis()
                sys.stdout = original_stdout
            print(f"[+] Report saved to {args.report}")
        else:
            helper.print_analysis()
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

