#!/usr/bin/env python3
"""
Advanced Packet Capture Analysis Tool

Deep analysis of pcap files to identify security issues,
encryption status, and sensitive data exposure.

Usage:
    python3 analyze_capture.py --files capture1.pcap capture2.pcap
    python3 analyze_capture.py --file capture.pcap --detailed
"""

import argparse
import sys
from scapy.all import rdpcap, IP, TCP, UDP, ESP, Raw, DNS
from collections import defaultdict, Counter
import re


class CaptureAnalyzer:
    """Advanced pcap file analyzer."""
    
    def __init__(self, pcap_files):
        self.pcap_files = pcap_files if isinstance(pcap_files, list) else [pcap_files]
        self.analyses = []
    
    def analyze_all(self, detailed=False):
        """Analyze all provided pcap files."""
        for pcap_file in self.pcap_files:
            print(f"\n{'='*70}")
            print(f"Analyzing: {pcap_file}")
            print(f"{'='*70}")
            
            analysis = self._analyze_file(pcap_file, detailed)
            self.analyses.append(analysis)
            
            self._print_analysis(analysis, detailed)
        
        # Compare if multiple files
        if len(self.analyses) > 1:
            self._compare_analyses()
    
    def _analyze_file(self, pcap_file, detailed=False):
        """Analyze a single pcap file."""
        try:
            packets = rdpcap(pcap_file)
        except Exception as e:
            print(f"[-] Error loading {pcap_file}: {e}")
            return None
        
        analysis = {
            'file': pcap_file,
            'total_packets': len(packets),
            'ip_packets': 0,
            'tcp_packets': 0,
            'udp_packets': 0,
            'encrypted_packets': 0,
            'plaintext_packets': 0,
            'http_packets': 0,
            'dns_packets': 0,
            'sensitive_data': [],
            'credentials_found': [],
            'protocols': Counter(),
            'ports': Counter(),
            'hosts': Counter(),
            'timeline': [],
        }
        
        for packet in packets:
            # Timeline
            if hasattr(packet, 'time'):
                analysis['timeline'].append(packet.time)
            
            # IP layer analysis
            if IP in packet:
                ip_pkt = packet[IP]
                analysis['ip_packets'] += 1
                analysis['hosts'][ip_pkt.src] += 1
                analysis['hosts'][ip_pkt.dst] += 1
                
                # Protocol detection
                if TCP in packet:
                    analysis['tcp_packets'] += 1
                    tcp_pkt = packet[TCP]
                    analysis['ports'][tcp_pkt.dport] += 1
                    analysis['ports'][tcp_pkt.sport] += 1
                    
                    # HTTP detection
                    if Raw in packet:
                        payload = packet[Raw].load
                        if b'HTTP' in payload or b'GET' in payload or b'POST' in payload:
                            analysis['http_packets'] += 1
                            analysis['sensitive_data'].extend(
                                self._extract_http_data(payload, detailed)
                            )
                    
                    analysis['protocols']['TCP'] += 1
                
                elif UDP in packet:
                    analysis['udp_packets'] += 1
                    udp_pkt = packet[UDP]
                    analysis['ports'][udp_pkt.dport] += 1
                    analysis['ports'][udp_pkt.sport] += 1
                    
                    # DNS detection
                    if DNS in packet:
                        analysis['dns_packets'] += 1
                        analysis['protocols']['DNS'] += 1
                    
                    analysis['protocols']['UDP'] += 1
                
                # Encryption detection
                if ESP in packet:
                    analysis['encrypted_packets'] += 1
                    analysis['protocols']['ESP/IPsec'] += 1
                elif Raw in packet:
                    analysis['plaintext_packets'] += 1
                    payload = packet[Raw].load
                    
                    # Extract sensitive data
                    analysis['sensitive_data'].extend(
                        self._find_sensitive_patterns(payload)
                    )
                    analysis['credentials_found'].extend(
                        self._find_credentials(payload)
                    )
        
        # Calculate duration
        if analysis['timeline']:
            analysis['duration'] = max(analysis['timeline']) - min(analysis['timeline'])
        else:
            analysis['duration'] = 0
        
        return analysis
    
    def _extract_http_data(self, payload, detailed=False):
        """Extract data from HTTP traffic."""
        findings = []
        
        # Look for common HTTP headers with sensitive data
        patterns = [
            (b'Authorization:', 'HTTP Authorization header'),
            (b'Cookie:', 'HTTP Cookie'),
            (b'X-API-Key:', 'API Key in header'),
            (b'password', 'Password in HTTP body'),
            (b'token', 'Token in HTTP body'),
        ]
        
        for pattern, description in patterns:
            if pattern in payload:
                findings.append(description)
                if detailed:
                    idx = payload.find(pattern)
                    context = payload[max(0, idx-10):min(len(payload), idx+50)]
                    try:
                        findings.append(f"  Context: {context.decode('utf-8', errors='ignore')}")
                    except:
                        pass
        
        return findings
    
    def _find_sensitive_patterns(self, payload):
        """Find sensitive data patterns."""
        findings = []
        
        # Credit card patterns
        cc_pattern = re.compile(rb'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b')
        if cc_pattern.search(payload):
            findings.append('Possible credit card number detected')
        
        # SSN patterns
        ssn_pattern = re.compile(rb'\b\d{3}-\d{2}-\d{4}\b')
        if ssn_pattern.search(payload):
            findings.append('Possible SSN detected')
        
        # Email addresses
        email_pattern = re.compile(rb'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        if email_pattern.search(payload):
            findings.append('Email address detected')
        
        # API keys (common patterns)
        api_key_patterns = [
            rb'[Aa][Pp][Ii][_\-]?[Kk][Ee][Yy][\s:=]+[\w\-]{20,}',
            rb'sk_live_\w+',
            rb'AKIA[0-9A-Z]{16}',
        ]
        for pattern in api_key_patterns:
            if re.search(pattern, payload):
                findings.append('Possible API key detected')
                break
        
        return findings
    
    def _find_credentials(self, payload):
        """Find credential patterns."""
        credentials = []
        
        # Common credential patterns
        patterns = [
            (rb'[Uu]ser[Nn]ame[\s:=]+[\w@\.-]+', 'Username'),
            (rb'[Pp]assword[\s:=]+[^\s\n\r]+', 'Password'),
            (rb'[Pp]asswd[\s:=]+[^\s\n\r]+', 'Password'),
            (rb'[Ll]ogin[\s:=]+[\w@\.-]+', 'Login'),
        ]
        
        for pattern, label in patterns:
            matches = re.findall(pattern, payload)
            for match in matches:
                try:
                    text = match.decode('utf-8', errors='ignore')
                    credentials.append(f"{label}: {text[:50]}")
                except:
                    credentials.append(f"{label}: [binary data]")
        
        return credentials
    
    def _print_analysis(self, analysis, detailed=False):
        """Print analysis results."""
        if not analysis:
            return
        
        print(f"\nTotal Packets: {analysis['total_packets']}")
        print(f"Duration: {analysis['duration']:.2f} seconds")
        if analysis['duration'] > 0:
            print(f"Packets/sec: {analysis['total_packets']/analysis['duration']:.2f}")
        
        print(f"\nProtocol Distribution:")
        print(f"  IP packets:    {analysis['ip_packets']}")
        print(f"  TCP packets:  {analysis['tcp_packets']}")
        print(f"  UDP packets:  {analysis['udp_packets']}")
        print(f"  HTTP packets: {analysis['http_packets']}")
        print(f"  DNS packets:  {analysis['dns_packets']}")
        
        print(f"\nSecurity Status:")
        print(f"  Encrypted (ESP): {analysis['encrypted_packets']}")
        print(f"  Plaintext:      {analysis['plaintext_packets']}")
        
        if analysis['total_packets'] > 0:
            enc_ratio = (analysis['encrypted_packets'] / analysis['total_packets']) * 100
            print(f"  Encryption:      {enc_ratio:.1f}%")
        
        if analysis['sensitive_data']:
            print(f"\n[!] SECURITY WARNING:")
            print(f"  Sensitive Data Findings: {len(analysis['sensitive_data'])}")
            for item in analysis['sensitive_data'][:10]:
                print(f"    - {item}")
        
        if analysis['credentials_found']:
            print(f"\n[!] CREDENTIAL EXPOSURE:")
            for cred in analysis['credentials_found'][:5]:
                print(f"    - {cred}")
        
        if detailed:
            print(f"\nTop Ports:")
            for port, count in analysis['ports'].most_common(10):
                print(f"  Port {port}: {count} packets")
            
            print(f"\nTop Hosts:")
            for host, count in analysis['hosts'].most_common(10):
                print(f"  {host}: {count} packets")
    
    def _compare_analyses(self):
        """Compare multiple analyses."""
        print(f"\n{'='*70}")
        print("COMPARATIVE ANALYSIS")
        print(f"{'='*70}")
        
        for i, analysis in enumerate(self.analyses):
            if not analysis:
                continue
            
            print(f"\nFile {i+1}: {analysis['file']}")
            print(f"  Total: {analysis['total_packets']}")
            print(f"  Encrypted: {analysis['encrypted_packets']} "
                  f"({analysis['encrypted_packets']/analysis['total_packets']*100:.1f}%)" 
                  if analysis['total_packets'] > 0 else "")
            print(f"  Sensitive findings: {len(analysis['sensitive_data'])}")
            print(f"  Credentials found: {len(analysis['credentials_found'])}")


def main():
    parser = argparse.ArgumentParser(
        description="Advanced packet capture analysis tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Analyze single file:
    python3 analyze_capture.py --file capture.pcap
  
  Analyze multiple files:
    python3 analyze_capture.py --files file1.pcap file2.pcap
  
  Detailed analysis:
    python3 analyze_capture.py --file capture.pcap --detailed
        """
    )
    
    parser.add_argument(
        "--file",
        help="Single pcap file to analyze"
    )
    
    parser.add_argument(
        "--files",
        nargs='+',
        help="Multiple pcap files to analyze and compare"
    )
    
    parser.add_argument(
        "--detailed",
        action="store_true",
        help="Show detailed analysis"
    )
    
    args = parser.parse_args()
    
    files = []
    if args.files:
        files = args.files
    elif args.file:
        files = [args.file]
    else:
        parser.print_help()
        sys.exit(1)
    
    analyzer = CaptureAnalyzer(files)
    analyzer.analyze_all(detailed=args.detailed)


if __name__ == "__main__":
    main()

