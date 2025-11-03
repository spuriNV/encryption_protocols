# Traffic Analysis Guide

This guide explains how to analyze network traffic captures to identify security issues and verify encryption effectiveness.

## Overview

Traffic analysis is a critical cybersecurity skill. By analyzing packet captures, you can:

- Identify unencrypted sensitive data
- Verify encryption is working correctly
- Detect security vulnerabilities
- Understand network communication patterns
- Perform forensic analysis

## Analysis Tools

### 1. Built-in Python Tools

#### `wireshark_helper.py`
General-purpose pcap analysis and comparison tool.

#### `analyze_capture.py`
Advanced analysis with detailed security findings.

#### `packet_sniffer.py`
Real-time packet capture and analysis.

### 2. External Tools

- **Wireshark**: GUI-based packet analyzer
- **tshark**: Command-line version of Wireshark
- **tcpdump**: Basic packet capture and analysis

## Analysis Workflows

### Workflow 1: Quick Security Check

**Purpose**: Quickly determine if traffic is encrypted and if sensitive data is exposed.

```bash
python3 tools/analyze_capture.py \
    --file capture.pcap \
    --detailed
```

**What to Look For**:
- Encryption ratio (should be 100% for protected traffic)
- Number of plaintext packets
- Sensitive data findings
- Credential exposure

### Workflow 2: Before/After Comparison

**Purpose**: Compare encrypted vs unencrypted traffic to demonstrate encryption effectiveness.

```bash
# Analyze both files
python3 scripts/wireshark_helper.py \
    --compare unencrypted.pcap encrypted.pcap
```

**Analysis Steps**:

1. **Encryption Status**
   ```
   File 1 (unencrypted):
     Encrypted: 0 (0.0%)
     Plaintext: 1000 (100.0%)
   
   File 2 (encrypted):
     Encrypted: 1000 (100.0%)
     Plaintext: 0 (0.0%)
   ```

2. **Sensitive Data Exposure**
   ```
   File 1 sensitive data instances: 47
   File 2 sensitive data instances: 0
   ```

3. **Conclusion**: Encryption is protecting the traffic

### Workflow 3: Deep Security Analysis

**Purpose**: Comprehensive security audit of network traffic.

```bash
python3 tools/analyze_capture.py \
    --files capture1.pcap capture2.pcap capture3.pcap \
    --detailed > security_audit.txt
```

**Analysis Components**:

1. **Protocol Analysis**
   - TCP vs UDP distribution
   - Application protocols (HTTP, DNS, etc.)
   - Port usage patterns

2. **Security Assessment**
   - Encryption status
   - Authentication mechanisms
   - Integrity protection

3. **Threat Detection**
   - Sensitive data exposure
   - Credential leakage
   - Unencrypted protocols

4. **Traffic Patterns**
   - Communication volumes
   - Host interactions
   - Temporal patterns

## Identifying Security Issues

### Issue 1: Unencrypted Sensitive Data

**Symptoms**:
```
[!] SECURITY WARNING:
  Sensitive Data Findings: 23
    - Possible credit card number detected
    - Password in HTTP body
    - Email address detected
    - Possible API key detected
```

**Analysis**:
- Review the specific packets containing sensitive data
- Identify which applications/protocols are exposing data
- Determine the scope of exposure

**Remediation**:
- Enable IPsec encryption
- Use TLS/SSL for application protocols
- Implement application-level encryption

### Issue 2: Weak Encryption Configuration

**Symptoms**:
```
Security Status:
  Encrypted (ESP): 850 (85.0%)
  Plaintext: 150 (15.0%)
  Encryption: 85.0%
```

**Analysis**:
- Some traffic is encrypted, but not all
- Identify which traffic is unencrypted
- Check if IPsec is configured for all required subnets

**Remediation**:
- Review IPsec configuration
- Ensure all sensitive subnets are covered
- Implement encryption for all critical traffic

### Issue 3: Credential Exposure

**Symptoms**:
```
[!] CREDENTIAL EXPOSURE:
    - Password: secret123
    - Username: admin
    - Login: user@example.com
```

**Analysis**:
- Credentials transmitted in plaintext
- Potential authentication bypass
- Risk of account compromise

**Remediation**:
- Use encrypted authentication (TLS, IPsec)
- Implement certificate-based authentication
- Use strong authentication mechanisms

### Issue 4: Traffic Pattern Analysis Vulnerability

**Even with encryption, attackers can analyze**:
- Packet sizes (reveals application types)
- Timing patterns (reveals user activity)
- Source/destination IPs (reveals communication partners)
- Volume patterns (reveals usage patterns)

**Mitigation**:
- Use IPsec tunnel mode
- Implement traffic padding
- Use traffic flow confidentiality (TFC)

## Wireshark Analysis

### Opening Captures in Wireshark

```bash
wireshark capture.pcap
# or
wireshark unencrypted.pcap encrypted.pcap
```

### Useful Wireshark Filters

**View only encrypted traffic**:
```
esp
```

**View unencrypted HTTP traffic**:
```
http && !esp
```

**View authentication attempts**:
```
tcp.port == 500 || tcp.port == 4500 || udp.port == 500 || udp.port == 4500
```

**View sensitive data**:
```
http.request.uri contains "password" || 
http.request.uri contains "login" ||
frame contains "password" ||
frame contains "secret"
```

### Analyzing ESP Packets

1. **Verify Encryption**:
   - Look for ESP (Encapsulating Security Payload) protocol
   - Payload should appear as random data
   - No readable text in payload

2. **Check Authentication**:
   - ESP packets should have authentication data
   - Verify integrity protection is enabled

3. **IKE/ISAKMP Analysis**:
   - Look for IKE phase 1 and phase 2 negotiations
   - Verify strong encryption algorithms
   - Check for Perfect Forward Secrecy

## Automated Analysis Scripts

### Generate Security Report

```bash
#!/bin/bash
# analyze_security.sh

CAPTURE_FILE=$1
REPORT_FILE="security_report_$(date +%Y%m%d_%H%M%S).txt"

echo "Security Analysis Report" > $REPORT_FILE
echo "Generated: $(date)" >> $REPORT_FILE
echo "Capture: $CAPTURE_FILE" >> $REPORT_FILE
echo "========================================" >> $REPORT_FILE
echo "" >> $REPORT_FILE

python3 tools/analyze_capture.py \
    --file $CAPTURE_FILE \
    --detailed >> $REPORT_FILE

echo "Report saved to: $REPORT_FILE"
```

### Continuous Monitoring

```bash
#!/bin/bash
# monitor_traffic.sh

INTERFACE=eth0
OUTPUT_DIR=./captures
INTERVAL=300  # 5 minutes

mkdir -p $OUTPUT_DIR

while true; do
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    CAPTURE_FILE="$OUTPUT_DIR/capture_$TIMESTAMP.pcap"
    
    echo "[*] Capturing traffic for 60 seconds..."
    sudo python3 scripts/packet_sniffer.py \
        --interface $INTERFACE \
        --output $CAPTURE_FILE \
        --timeout 60
    
    echo "[*] Analyzing capture..."
    python3 tools/analyze_capture.py \
        --file $CAPTURE_FILE \
        --detailed > "$OUTPUT_DIR/analysis_$TIMESTAMP.txt"
    
    echo "[*] Waiting $INTERVAL seconds until next capture..."
    sleep $INTERVAL
done
```

## Best Practices

### 1. Regular Analysis Schedule

- **Daily**: Automated security scans
- **Weekly**: Detailed protocol analysis
- **Monthly**: Comprehensive security audit
- **Ad-hoc**: After security incidents or changes

### 2. Capture Strategy

- **Before changes**: Baseline captures
- **During testing**: Detailed monitoring
- **After implementation**: Verification captures
- **Incident response**: Forensic captures

### 3. Documentation

- Document all analysis findings
- Maintain capture archives
- Track security improvements
- Report compliance status

### 4. Tool Maintenance

- Keep analysis tools updated
- Validate analysis results
- Cross-reference multiple tools
- Verify tool accuracy

## Advanced Analysis Techniques

### 1. Statistical Analysis

Analyze traffic patterns:
```python
# Example: Calculate encryption coverage
encrypted_packets = analysis['encrypted_packets']
total_packets = analysis['total_packets']
coverage = (encrypted_packets / total_packets) * 100
```

### 2. Temporal Analysis

Track encryption usage over time:
```bash
# Capture at intervals
for i in {1..10}; do
    sudo python3 scripts/packet_sniffer.py \
        --interface eth0 \
        --output "capture_$(date +%H%M%S).pcap" \
        --timeout 30
    sleep 60
done

# Analyze trends
python3 tools/analyze_capture.py \
    --files capture_*.pcap \
    --detailed
```

### 3. Protocol-Specific Analysis

Focus on specific protocols:
```bash
# HTTP analysis
tshark -r capture.pcap -Y "http" -T fields \
    -e http.request.uri -e http.request.method

# DNS analysis
tshark -r capture.pcap -Y "dns" -T fields \
    -e dns.qry.name -e dns.resp.addr
```

## Reporting and Visualization

### Generate HTML Report

```python
# Example: Generate HTML report
report = f"""
<html>
<head><title>Security Analysis Report</title></head>
<body>
<h1>Traffic Analysis Report</h1>
<h2>Encryption Status</h2>
<p>Encrypted: {encrypted} ({enc_ratio}%)</p>
<p>Plaintext: {plaintext} ({plain_ratio}%)</p>
<h2>Security Findings</h2>
<ul>
{''.join([f'<li>{finding}</li>' for finding in findings])}
</ul>
</body>
</html>
"""
```

## Troubleshooting Analysis Issues

### Issue: Cannot read pcap file

**Solution**:
```bash
# Check file permissions
ls -l capture.pcap

# Verify file format
file capture.pcap

# Check if file is corrupted
tshark -r capture.pcap -c 1
```

### Issue: Analysis shows no packets

**Possible causes**:
- Capture file is empty
- Wrong interface captured
- Capture filter too restrictive

**Solution**:
```bash
# Verify file has packets
python3 -c "from scapy.all import rdpcap; print(len(rdpcap('capture.pcap')))"

# Check capture interface
ip addr show
```

### Issue: Cannot identify encryption

**Solution**:
```bash
# Look for ESP packets specifically
tshark -r capture.pcap -Y "esp"

# Check IKE negotiations
tshark -r capture.pcap -Y "ike"
```

## Conclusion

Regular traffic analysis is essential for:
- Verifying encryption effectiveness
- Detecting security vulnerabilities
- Compliance verification
- Incident investigation
- Security improvement

Use the tools and techniques in this guide to maintain strong network security posture.

