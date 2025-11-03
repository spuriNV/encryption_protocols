# Quick Start Guide

Get up and running with the IPsec Encryption Demo in 5 minutes!

## Prerequisites Check

```bash
# Check Python
python3 --version

# Check if running Linux (or macOS with Linux VM)
uname -a

# Check sudo/root access
sudo -v
```

## Installation (One Command)

```bash
sudo ./setup.sh
```

This will:
- Install StrongSwan, Wireshark, and dependencies
- Setup IPsec configuration files
- Start the StrongSwan service
- Install Python packages

⚠️ **Important**: After setup, update `/etc/ipsec.secrets` with strong keys!

## Generate Secure Keys

```bash
# Generate a random 64-character key
openssl rand -hex 32

# Update /etc/ipsec.secrets with your generated keys
sudo nano /etc/ipsec.secrets
```

## Verify Installation

```bash
# Check IPsec status
sudo ipsec status

# Test Python scripts
python3 scripts/ipsec_manager.py --action status
```

## Quick Demo (3 Steps)

### Step 1: Capture Unencrypted Traffic

```bash
# Terminal 1: Start packet capture
sudo python3 scripts/packet_sniffer.py \
    --interface eth0 \
    --output before.pcap \
    --timeout 30

# Terminal 2: Generate sensitive traffic
python3 scripts/traffic_generator.py \
    --target 192.168.1.100 \
    --type plaintext \
    --count 20
```

### Step 2: Enable IPsec Encryption

```bash
sudo python3 scripts/ipsec_manager.py \
    --action setup \
    --conn site-to-site
```

### Step 3: Capture Encrypted Traffic & Compare

```bash
# Capture encrypted traffic
sudo python3 scripts/packet_sniffer.py \
    --interface eth0 \
    --output after.pcap \
    --timeout 30

# Compare results
python3 scripts/wireshark_helper.py \
    --compare before.pcap after.pcap
```

## Interactive Demo

Run the interactive demonstration:

```bash
sudo ./demo.sh
```

This provides a menu-driven interface for all features.

## What You'll See

**Before Encryption:**
- ✅ Plaintext passwords and credentials visible
- ✅ HTTP headers and cookies exposed
- ✅ Sensitive data readable in packets

**After Encryption:**
- ✅ Only ESP (encrypted) packets visible
- ✅ No readable data
- ✅ All traffic protected

## Next Steps

- Read `docs/SETUP.md` for detailed configuration
- Try attack simulations in `docs/ATTACKS.md`
- Learn analysis techniques in `docs/ANALYSIS.md`

## Troubleshooting

**IPsec won't start?**
```bash
sudo systemctl status strongswan
sudo journalctl -u strongswan -n 50
```

**Can't capture packets?**
```bash
# Add user to wireshark group
sudo usermod -a -G wireshark $USER
# Or run with sudo
```

**Connection fails?**
- Check firewall rules (ports 500, 4500 UDP)
- Verify keys match on both sides
- Review network configuration

## Quick Reference

| Command | Description |
|---------|-------------|
| `sudo ipsec status` | Show IPsec status |
| `sudo ipsec up <conn>` | Start connection |
| `sudo ipsec down <conn>` | Stop connection |
| `python3 scripts/ipsec_manager.py --action status` | Python status check |
| `sudo python3 scripts/packet_sniffer.py -i eth0 -o cap.pcap` | Capture packets |

For more details, see the full documentation in the `docs/` directory.

