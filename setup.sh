#!/bin/bash
#
# IPsec Encryption Demo - Setup Script
# 
# This script automates the setup of the IPsec demonstration environment

set -e

echo "=========================================="
echo "IPsec Encryption Demo - Setup Script"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "ERROR: Please run as root or with sudo"
    echo "Usage: sudo ./setup.sh"
    exit 1
fi

# Detect Linux distribution
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
else
    echo "ERROR: Cannot detect Linux distribution"
    exit 1
fi

echo "[*] Detected OS: $OS"
echo ""

# Install dependencies based on OS
echo "[*] Installing system dependencies..."
if [ "$OS" == "ubuntu" ] || [ "$OS" == "debian" ]; then
    apt-get update
    apt-get install -y strongswan strongswan-pki libstrongswan-extra-plugins \
                       wireshark tshark tcpdump \
                       python3 python3-pip \
                       iptables net-tools
elif [ "$OS" == "fedora" ] || [ "$OS" == "rhel" ] || [ "$OS" == "centos" ]; then
    yum install -y strongswan strongswan-libipsec \
                   wireshark tshark tcpdump \
                   python3 python3-pip \
                   iptables net-tools
else
    echo "WARNING: Unknown distribution. Please install dependencies manually."
    echo "Required packages: strongswan, wireshark, python3, tcpdump"
fi

# Install Python dependencies
echo ""
echo "[*] Installing Python dependencies..."
pip3 install -r requirements.txt

# Setup IPsec configuration
echo ""
echo "[*] Setting up IPsec configuration..."

# Backup existing configs if they exist
if [ -f /etc/ipsec.conf ]; then
    echo "[!] Backing up existing /etc/ipsec.conf"
    cp /etc/ipsec.conf /etc/ipsec.conf.backup.$(date +%Y%m%d_%H%M%S)
fi

if [ -f /etc/ipsec.secrets ]; then
    echo "[!] Backing up existing /etc/ipsec.secrets"
    cp /etc/ipsec.secrets /etc/ipsec.secrets.backup.$(date +%Y%m%d_%H%M%S)
fi

# Copy configuration files
cp config/ipsec.conf /etc/ipsec.conf
cp config/ipsec.secrets /etc/ipsec.secrets
chmod 600 /etc/ipsec.secrets

# Copy StrongSwan config if directory exists
if [ -d /etc/strongswan ]; then
    if [ -f /etc/strongswan/strongswan.conf ]; then
        cp /etc/strongswan/strongswan.conf /etc/strongswan/strongswan.conf.backup.$(date +%Y%m%d_%H%M%S)
    fi
    cp config/strongswan.conf /etc/strongswan/strongswan.conf
fi

# Generate warning about keys
echo ""
echo "=========================================="
echo "SECURITY WARNING"
echo "=========================================="
echo "The default keys in /etc/ipsec.secrets are INSECURE."
echo "Please generate strong random keys and update /etc/ipsec.secrets"
echo ""
echo "To generate a secure key:"
echo "  openssl rand -hex 32"
echo "  # or"
echo "  pwgen -s 64 1"
echo ""
echo "Then edit /etc/ipsec.secrets with your generated keys"
echo "=========================================="
echo ""

# Start StrongSwan service
echo "[*] Starting StrongSwan service..."
systemctl enable strongswan
systemctl start strongswan

# Check service status
if systemctl is-active --quiet strongswan; then
    echo "[+] StrongSwan service is running"
else
    echo "[-] WARNING: StrongSwan service may not be running correctly"
    echo "    Check status with: systemctl status strongswan"
fi

# Test IPsec configuration
echo ""
echo "[*] Testing IPsec configuration..."
ipsec rereadsecrets
ipsec reload

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Generate secure keys and update /etc/ipsec.secrets"
echo "2. Review and update /etc/ipsec.conf for your network"
echo "3. Test configuration: sudo ipsec status"
echo "4. Read docs/SETUP.md for detailed configuration"
echo ""
echo "For demonstration:"
echo "  See docs/ATTACKS.md for attack simulations"
echo "  See docs/ANALYSIS.md for traffic analysis"
echo ""

