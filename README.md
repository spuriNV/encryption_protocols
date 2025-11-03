# IPsec/MACsec Encryption Demo - Cybersecurity Focus

A comprehensive demonstration of IPsec and MACsec encryption protocols with emphasis on cybersecurity principles, attack simulation, and security analysis.

## Overview

This project demonstrates secure communication using IPsec tunnels (VPN-like) and MACsec (link-level encryption), with a focus on:

- **Confidentiality**: Data encryption to prevent eavesdropping
- **Integrity**: Detection of data tampering
- **Authentication**: Verifying communication partners
- **Attack Simulation**: Demonstrating vulnerabilities before encryption

## Features

### 1. IPsec Tunnel Management
- Automated IPsec tunnel setup and teardown using StrongSwan
- Configurable encryption algorithms and key exchange methods
- Support for both IKEv1 and IKEv2 protocols

### 2. Attack Simulation
- **Packet Sniffing Attack**: Capture and analyze unencrypted traffic
- **Man-in-the-Middle (MITM) Detection**: Demonstrate how encryption prevents MITM attacks
- **Traffic Analysis**: Before/after encryption comparison

### 3. Security Analysis
- Wireshark packet capture analysis
- Encryption verification
- Traffic pattern analysis
- Key exchange protocol inspection

### 4. Threat Resilience Testing
- Automated tunnel setup/teardown to simulate network disruptions
- Resilience testing under various network conditions
- Failover and recovery scenarios

## Project Structure

```
.
├── README.md                 # This file
├── QUICKSTART.md             # Quick start guide
├── LICENSE                   # MIT License
├── requirements.txt          # Python dependencies
├── setup.sh                  # Automated setup script
├── demo.sh                   # Interactive demonstration script
├── .gitignore                # Git ignore patterns
├── config/                   # IPsec configuration files
│   ├── ipsec.conf           # StrongSwan configuration
│   ├── ipsec.secrets        # Pre-shared keys (template)
│   └── strongswan.conf      # StrongSwan daemon config
├── scripts/                  # Automation scripts
│   ├── ipsec_manager.py     # IPsec tunnel management
│   ├── packet_sniffer.py    # Attack simulation: packet sniffing
│   ├── traffic_generator.py # Generate test traffic
│   └── wireshark_helper.py  # Wireshark analysis utilities
├── tools/                    # Helper tools
│   └── analyze_capture.py   # Advanced pcap analysis
├── examples/                 # Example scripts
│   ├── basic_test.py        # Basic IPsec test example
│   └── capture_comparison.py # Capture comparison demo
├── docs/                     # Documentation
│   ├── SETUP.md             # Setup instructions
│   ├── ATTACKS.md           # Attack simulation guide
│   └── ANALYSIS.md          # Traffic analysis guide
└── .github/                  # GitHub workflows
    └── workflows/
        └── security-check.yml # Security validation workflow
```

## Prerequisites

### System Requirements
- Linux system (Ubuntu/Debian recommended)
- Root/administrator access for IPsec configuration
- Python 3.8+

### Software Dependencies
- **StrongSwan**: IPsec VPN implementation
  ```bash
  sudo apt-get install strongswan strongswan-pki
  ```
- **Wireshark**: Network protocol analyzer
  ```bash
  sudo apt-get install wireshark
  ```
- **tcpdump**: Packet capture tool
  ```bash
  sudo apt-get install tcpdump
  ```

### Python Dependencies
```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Setup IPsec Configuration
```bash
sudo cp config/ipsec.conf /etc/ipsec.conf
sudo cp config/ipsec.secrets /etc/ipsec.secrets
sudo chmod 600 /etc/ipsec.secrets
```

### 2. Start IPsec Service
```bash
sudo systemctl start strongswan
sudo systemctl enable strongswan
```

### 3. Run Attack Simulation (Before Encryption)
```bash
sudo python3 scripts/packet_sniffer.py --interface eth0 --output unencrypted.pcap
```

### 4. Setup IPsec Tunnel
```bash
sudo python3 scripts/ipsec_manager.py --action setup --config config/ipsec.conf
```

### 5. Capture Encrypted Traffic
```bash
sudo python3 scripts/packet_sniffer.py --interface eth0 --output encrypted.pcap
```

### 6. Analyze with Wireshark
```bash
wireshark unencrypted.pcap encrypted.pcap
```

Or use the analysis script:
```bash
python3 tools/analyze_capture.py --files unencrypted.pcap encrypted.pcap
```

## Cybersecurity Learning Objectives

1. **Encryption Fundamentals**
   - Understand symmetric vs asymmetric encryption
   - Learn about key exchange protocols (IKE/ISAKMP)
   - Explore encryption algorithms (AES, 3DES, etc.)

2. **Attack Vectors**
   - Packet sniffing vulnerabilities
   - Man-in-the-Middle attacks
   - Traffic analysis and metadata leakage

3. **Defense Mechanisms**
   - How IPsec prevents attacks
   - Encryption strength and algorithm selection
   - Key management and rotation

4. **Security Analysis**
   - Traffic inspection techniques
   - Identifying encrypted vs unencrypted traffic
   - Protocol analysis and detection

## Security Considerations

⚠️ **Warning**: This project is for educational and demonstration purposes only.

- Never use weak keys or default passwords in production
- Follow proper key management practices
- Regularly update encryption algorithms
- Monitor and audit security configurations
- Follow your organization's security policies

## License

This project is provided for educational purposes.

## Contributing

This is a demonstration project. Feel free to fork and modify for your own learning purposes.

