# Attack Simulation Guide

This guide demonstrates various attack scenarios and how IPsec encryption prevents them.

## Overview

The attack simulations in this project are designed for **educational purposes** to demonstrate:

1. The vulnerability of unencrypted communications
2. How easy it is to intercept network traffic
3. The importance of encryption (IPsec/MACsec)
4. What attackers can see without proper protection

⚠️ **WARNING**: Only run these attacks on networks you own or have explicit permission to test.

## Attack Scenarios

### 1. Packet Sniffing Attack

**Objective**: Demonstrate how unencrypted traffic can be intercepted and analyzed.

**Attack Description**:
Packet sniffing is one of the most common network attacks. An attacker on the same network segment can capture all traffic, reading sensitive data in plaintext.

#### Simulation Steps

**Step 1: Capture Unencrypted Traffic**

On the attacker machine:
```bash
sudo python3 scripts/packet_sniffer.py \
    --interface eth0 \
    --output unencrypted_capture.pcap \
    --timeout 60
```

**Step 2: Generate Test Traffic**

On another terminal, generate traffic with sensitive data:
```bash
python3 scripts/traffic_generator.py \
    --target 192.168.1.100 \
    --type plaintext \
    --count 20
```

**Step 3: Analyze Captured Data**

```bash
python3 tools/analyze_capture.py \
    --file unencrypted_capture.pcap \
    --detailed
```

**What You'll See**:
- Plaintext passwords, usernames, API keys
- HTTP headers and cookies
- Email addresses and personal information
- Unencrypted protocol data

#### Expected Results

The analysis will show:
- **Plaintext packets**: All captured traffic
- **Sensitive data**: Passwords, credentials, personal info
- **Protocol analysis**: HTTP, TCP, UDP traffic
- **Security warning**: Multiple instances of exposed data

---

### 2. Before/After Encryption Comparison

**Objective**: Show the difference between encrypted and unencrypted traffic.

#### Procedure

**Phase 1: Capture Without Encryption**

```bash
# Terminal 1: Start packet capture
sudo python3 scripts/packet_sniffer.py \
    --interface eth0 \
    --output before_encryption.pcap \
    --timeout 30

# Terminal 2: Generate traffic
python3 scripts/traffic_generator.py \
    --target 192.168.1.100 \
    --type plaintext \
    --count 30
```

**Phase 2: Enable IPsec Encryption**

```bash
# Setup IPsec tunnel
sudo python3 scripts/ipsec_manager.py \
    --action setup \
    --conn site-to-site

# Verify encryption is active
sudo ipsec statusall
```

**Phase 3: Capture With Encryption**

```bash
# Terminal 1: Capture encrypted traffic
sudo python3 scripts/packet_sniffer.py \
    --interface eth0 \
    --output after_encryption.pcap \
    --filter "esp" \
    --timeout 30

# Terminal 2: Generate traffic (same as before)
python3 scripts/traffic_generator.py \
    --target 192.168.2.100 \
    --type plaintext \
    --count 30
```

**Phase 4: Compare Results**

```bash
# Compare the two captures
python3 scripts/wireshark_helper.py \
    --compare before_encryption.pcap after_encryption.pcap

# Or use advanced analysis
python3 tools/analyze_capture.py \
    --files before_encryption.pcap after_encryption.pcap \
    --detailed
```

#### Expected Results

**Before Encryption (unencrypted_capture.pcap)**:
- ✅ All data readable in plaintext
- ✅ Sensitive information exposed
- ✅ Protocol headers visible
- ✅ Full packet contents accessible

**After Encryption (encrypted_capture.pcap)**:
- ✅ Only ESP (Encapsulating Security Payload) packets visible
- ✅ No readable data
- ✅ Encrypted payload (looks like random data)
- ✅ No sensitive information exposed

---

### 3. Traffic Pattern Analysis Attack

**Objective**: Show how even encrypted traffic can reveal metadata.

#### Procedure

```bash
# Capture encrypted traffic
sudo python3 scripts/packet_sniffer.py \
    --interface eth0 \
    --output pattern_analysis.pcap \
    --timeout 120

# Generate varied traffic patterns
python3 scripts/traffic_generator.py --target 192.168.1.100 --type http --count 50
python3 scripts/traffic_generator.py --target 192.168.1.100 --type tcp --count 30
```

#### Analysis

```bash
python3 tools/analyze_capture.py \
    --file pattern_analysis.pcap \
    --detailed
```

**What Attackers Can Still See (Even With Encryption)**:
- Packet sizes and timing
- Source and destination IPs
- Traffic volume and patterns
- Connection duration
- Metadata that can be used for traffic analysis attacks

**Mitigation**: Use IPsec in tunnel mode with padding and traffic flow confidentiality.

---

### 4. Man-in-the-Middle (MITM) Attack Prevention

**Objective**: Demonstrate how IPsec prevents MITM attacks through authentication.

#### Attack Scenario (Without IPsec)

Without IPsec, an attacker could:
1. Position themselves between two communicating hosts
2. Intercept and modify traffic
3. Impersonate either endpoint
4. Steal credentials or inject malicious data

#### Protection with IPsec

IPsec prevents MITM attacks through:
1. **Authentication**: Both parties must prove their identity
2. **Key Exchange**: Secure IKE/ISAKMP prevents key interception
3. **Integrity Checks**: Modified packets are detected and discarded
4. **Certificate-based Auth**: Optional certificate authentication adds another layer

#### Demonstration

```bash
# Setup IPsec with authentication
sudo python3 scripts/ipsec_manager.py --action setup --conn site-to-site

# Attempt to capture and analyze (will only see encrypted ESP packets)
sudo python3 scripts/packet_sniffer.py \
    --interface eth0 \
    --output mitm_test.pcap \
    --timeout 30

# Verify encryption is protecting the connection
sudo ipsec statusall
```

**Result**: Even if an attacker captures packets, they cannot:
- Read the content (encrypted)
- Modify without detection (integrity protection)
- Impersonate endpoints (authentication required)

---

### 5. Threat Resilience Testing

**Objective**: Test system resilience to network disruptions and attacks.

#### Automated Resilience Test

```bash
# Run automated setup/teardown cycles
sudo python3 scripts/ipsec_manager.py \
    --action test \
    --conn site-to-site \
    --iterations 10 \
    --delay 5
```

This simulates:
- Network disruptions
- Connection failures
- Automatic recovery
- Failover scenarios

#### Expected Output

```
[+] Starting resilience test for 'site-to-site'
    Iterations: 10
    Delay between cycles: 5s
------------------------------------------------------------

[+] Iteration 1/10
[+] Setting up IPsec connection: site-to-site
[+] Connection 'site-to-site' established successfully
[+] Tearing down IPsec connection: site-to-site
...

[+] Resilience Test Results:
    Successful: 10/10
    Failed: 0/10
    Success Rate: 100.0%
```

---

## Attack Analysis Workflow

### Complete Attack Simulation Workflow

1. **Setup Environment**
   ```bash
   # Follow docs/SETUP.md first
   ```

2. **Capture Baseline (No Encryption)**
   ```bash
   sudo python3 scripts/packet_sniffer.py \
       --interface eth0 \
       --output attack_baseline.pcap \
       --timeout 60
   ```

3. **Generate Sensitive Traffic**
   ```bash
   python3 scripts/traffic_generator.py \
       --target <target_ip> \
       --type plaintext \
       --count 50
   ```

4. **Analyze Attack Results**
   ```bash
   python3 tools/analyze_capture.py \
       --file attack_baseline.pcap \
       --detailed
   ```

5. **Enable IPsec Protection**
   ```bash
   sudo python3 scripts/ipsec_manager.py --action setup --conn site-to-site
   ```

6. **Repeat Capture (With Encryption)**
   ```bash
   sudo python3 scripts/packet_sniffer.py \
       --interface eth0 \
       --output protected_traffic.pcap \
       --filter "esp" \
       --timeout 60
   ```

7. **Compare Results**
   ```bash
   python3 scripts/wireshark_helper.py \
       --compare attack_baseline.pcap protected_traffic.pcap
   ```

8. **Generate Security Report**
   ```bash
   python3 tools/analyze_capture.py \
       --files attack_baseline.pcap protected_traffic.pcap \
       --detailed > security_report.txt
   ```

## Ethical Considerations

⚠️ **IMPORTANT**: 

1. **Only test on your own networks** or with explicit written permission
2. **Never intercept traffic** on networks you don't own
3. **Respect privacy laws** - unauthorized interception is illegal
4. **Use for education** - These tools are for learning, not malicious purposes
5. **Secure your lab** - Isolate test networks from production

## Mitigation Strategies

Based on the attack simulations, here are key mitigation strategies:

1. **Always Use Encryption**
   - Enable IPsec for sensitive communications
   - Use MACsec for link-level protection
   - Encrypt all application traffic (TLS/SSL)

2. **Strong Authentication**
   - Use strong pre-shared keys (64+ characters)
   - Implement certificate-based authentication
   - Enable Perfect Forward Secrecy (PFS)

3. **Network Segmentation**
   - Isolate sensitive networks
   - Use VLANs and firewalls
   - Implement zero-trust architecture

4. **Monitoring and Detection**
   - Monitor for unauthorized packet capture
   - Use intrusion detection systems (IDS)
   - Log and audit network activity

5. **Regular Security Testing**
   - Perform penetration testing
   - Test encryption effectiveness
   - Verify security configurations

## Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [IPsec Security Architecture](https://tools.ietf.org/html/rfc4301)

