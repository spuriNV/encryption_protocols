# IPsec Setup Guide

This guide walks you through setting up the IPsec encryption demo environment.

## Prerequisites

### System Requirements
- Linux distribution (Ubuntu 20.04+ or Debian 10+ recommended)
- Root or sudo access
- Network interface for testing
- Python 3.8 or later

### Install Required Software

#### 1. StrongSwan (IPsec Implementation)
```bash
sudo apt-get update
sudo apt-get install -y strongswan strongswan-pki libstrongswan-extra-plugins
```

#### 2. Wireshark (Packet Analysis)
```bash
sudo apt-get install -y wireshark tshark
```

#### 3. Python Dependencies
```bash
pip3 install -r requirements.txt
# Or with sudo if needed:
sudo pip3 install -r requirements.txt
```

#### 4. Additional Tools
```bash
sudo apt-get install -y tcpdump iptables net-tools
```

## Configuration Setup

### Step 1: Copy Configuration Files

```bash
# Copy IPsec configuration
sudo cp config/ipsec.conf /etc/ipsec.conf

# Copy secrets file
sudo cp config/ipsec.secrets /etc/ipsec.secrets

# Set secure permissions on secrets file
sudo chmod 600 /etc/ipsec.secrets

# Copy StrongSwan daemon configuration
sudo cp config/strongswan.conf /etc/strongswan/strongswan.conf
```

### Step 2: Generate Strong Keys

⚠️ **IMPORTANT**: Replace the default keys in `/etc/ipsec.secrets` with strong, randomly generated keys.

```bash
# Generate a random 32-character key
openssl rand -hex 32

# Or use pwgen if available
sudo apt-get install pwgen
pwgen -s 64 1
```

Edit `/etc/ipsec.secrets` and replace the example keys with your generated keys.

### Step 3: Configure Network Interfaces

Identify your network interfaces:
```bash
ip addr show
# or
ifconfig
```

Update the configuration files if needed to match your network setup:
- Local subnet: Update `leftsubnet` in `ipsec.conf`
- Remote subnet: Update `rightsubnet` in `ipsec.conf`
- Remote IP: Update `right=` in `ipsec.conf`

### Step 4: Start StrongSwan Service

```bash
# Start the service
sudo systemctl start strongswan

# Enable auto-start on boot
sudo systemctl enable strongswan

# Check status
sudo systemctl status strongswan

# View logs
sudo journalctl -u strongswan -f
```

## Testing the Setup

### Test 1: Verify IPsec is Running
```bash
sudo ipsec status
```

Expected output should show:
```
Status of IKE charon daemon (strongSwan 5.x.x, Linux, x86_64):
  uptime: XX seconds, since YYYY-MM-DD HH:MM:SS
  ...
```

### Test 2: List Configured Connections
```bash
sudo ipsec listall
```

### Test 3: Test Connection Setup (Manual)
```bash
# Load a connection
sudo ipsec up site-to-site

# Check status
sudo ipsec statusall

# Teardown
sudo ipsec down site-to-site
```

### Test 4: Test with Python Scripts
```bash
# Check status using automation script
sudo python3 scripts/ipsec_manager.py --action status

# List connections
sudo python3 scripts/ipsec_manager.py --action list
```

## Troubleshooting

### Issue: IPsec service fails to start
**Solution:**
```bash
# Check configuration syntax
sudo ipsec rereadsecrets
sudo ipsec reload

# Check logs
sudo journalctl -u strongswan -n 50
```

### Issue: Connection fails to establish
**Possible causes:**
1. **Firewall blocking**: Ensure UDP ports 500 (IKE) and 4500 (NAT-T) are open
   ```bash
   sudo ufw allow 500/udp
   sudo ufw allow 4500/udp
   # or
   sudo iptables -A INPUT -p udp --dport 500 -j ACCEPT
   sudo iptables -A INPUT -p udp --dport 4500 -j ACCEPT
   ```

2. **Key mismatch**: Verify keys in `/etc/ipsec.secrets` match on both sides

3. **Network routing**: Ensure routes exist for remote subnets

4. **Check detailed logs**:
   ```bash
   sudo ipsec statusall
   sudo tail -f /var/log/strongswan.log
   ```

### Issue: Cannot capture packets
**Solution:**
```bash
# Add user to wireshark group
sudo usermod -a -G wireshark $USER

# Or run with sudo
sudo python3 scripts/packet_sniffer.py ...
```

## Network Configuration Examples

### Two-Node Setup

**Node A (Left):**
- IP: 192.168.1.10
- Subnet: 192.168.1.0/24
- Connection name: site-to-site
- Left ID: @left.local

**Node B (Right):**
- IP: 192.168.2.10
- Subnet: 192.168.2.0/24
- Connection name: site-to-site
- Right ID: @right.remote

Both nodes must have:
- Matching connection configurations
- Same pre-shared keys
- Network connectivity between them

## Next Steps

Once setup is complete:
1. Proceed to `docs/ATTACKS.md` for attack simulations
2. Review `docs/ANALYSIS.md` for traffic analysis techniques
3. Run the demonstration workflow in `README.md`

## Security Best Practices

1. **Never commit secrets**: The `ipsec.secrets` file is in `.gitignore`
2. **Use strong keys**: Minimum 64 characters, randomly generated
3. **Restrict file permissions**: `chmod 600` for secrets file
4. **Monitor logs**: Regularly check for authentication failures
5. **Keep updated**: Regularly update StrongSwan and system packages
6. **Use certificates**: Consider certificate-based authentication for production

## Additional Resources

- [StrongSwan Documentation](https://www.strongswan.org/documentation.html)
- [IPsec RFC 4301](https://tools.ietf.org/html/rfc4301)
- [IKEv2 RFC 7296](https://tools.ietf.org/html/rfc7296)

