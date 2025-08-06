#!/bin/bash

# ScoutAI Service Installation Script
# This script installs ScoutAI as a systemd service

set -e

echo "🚀 Installing ScoutAI as a systemd service..."

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo "❌ This script must be run as root (use sudo)"
   exit 1
fi

# Configuration
SERVICE_NAME="scoutai"
SERVICE_USER="scoutai"
SERVICE_GROUP="scoutai"
INSTALL_DIR="/opt/scoutai"
SERVICE_FILE="/etc/systemd/system/scoutai.service"
DATA_DIR="/opt/scoutai/data"
LOGS_DIR="/opt/scoutai/logs"

echo "📋 Configuration:"
echo "  Service Name: $SERVICE_NAME"
echo "  Service User: $SERVICE_USER"
echo "  Install Directory: $INSTALL_DIR"
echo "  Data Directory: $DATA_DIR"
echo "  Logs Directory: $LOGS_DIR"

# Create service user and group
echo "👤 Creating service user and group..."
if ! id "$SERVICE_USER" &>/dev/null; then
    useradd --system --shell /bin/false --home-dir "$INSTALL_DIR" --create-home "$SERVICE_USER"
    echo "✅ Created user: $SERVICE_USER"
else
    echo "ℹ️  User $SERVICE_USER already exists"
fi

# Create install directory
echo "📁 Creating installation directory..."
mkdir -p "$INSTALL_DIR"
mkdir -p "$DATA_DIR"
mkdir -p "$LOGS_DIR"

# Copy application files
echo "📦 Copying application files..."
cp -r . "$INSTALL_DIR/"
chown -R "$SERVICE_USER:$SERVICE_GROUP" "$INSTALL_DIR"

# Set up Python virtual environment
echo "🐍 Setting up Python virtual environment..."
cd "$INSTALL_DIR"
sudo -u "$SERVICE_USER" python3 -m venv venv
sudo -u "$SERVICE_USER" venv/bin/pip install --upgrade pip
sudo -u "$SERVICE_USER" venv/bin/pip install -r requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
sudo -u "$SERVICE_USER" venv/bin/playwright install chromium

# Create data and logs directories with proper permissions
echo "📂 Setting up data and logs directories..."
mkdir -p "$DATA_DIR" "$LOGS_DIR"
chown -R "$SERVICE_USER:$SERVICE_GROUP" "$DATA_DIR" "$LOGS_DIR"
chmod 755 "$DATA_DIR" "$LOGS_DIR"

# Copy service files
echo "⚙️  Installing systemd services..."
cp scoutai.service "$SERVICE_FILE"
cp scoutai-api.service "/etc/systemd/system/scoutai-api.service"
chmod 644 "$SERVICE_FILE" "/etc/systemd/system/scoutai-api.service"

# Reload systemd and enable service
echo "🔄 Reloading systemd..."
systemctl daemon-reload

echo "✅ Enabling services..."
systemctl enable "$SERVICE_NAME"
systemctl enable "scoutai-api"

echo "🚀 Starting services..."
systemctl start "$SERVICE_NAME"
systemctl start "scoutai-api"

# Check service status
echo "📊 Checking service status..."
if systemctl is-active --quiet "$SERVICE_NAME" && systemctl is-active --quiet "scoutai-api"; then
    echo "✅ Services are running successfully!"
    echo "🌐 Web Interface: http://localhost:5000"
    echo "🔌 API Documentation: http://localhost:8003/docs"
else
    echo "❌ Some services failed to start. Check logs with:"
    echo "   journalctl -u $SERVICE_NAME"
    echo "   journalctl -u scoutai-api"
    exit 1
fi

echo ""
echo "🎉 ScoutAI service installation completed!"
echo ""
echo "📋 Service Management Commands:"
echo "  Start services:   sudo systemctl start $SERVICE_NAME scoutai-api"
echo "  Stop services:    sudo systemctl stop $SERVICE_NAME scoutai-api"
echo "  Restart services: sudo systemctl restart $SERVICE_NAME scoutai-api"
echo "  Check status:     sudo systemctl status $SERVICE_NAME scoutai-api"
echo "  View logs:        sudo journalctl -u $SERVICE_NAME -f"
echo "  View API logs:    sudo journalctl -u scoutai-api -f"
echo ""
echo "🌐 Access the web interface at: http://localhost:5000"
echo "📖 API documentation at: http://localhost:8003/docs"
echo ""
echo "📁 Installation directory: $INSTALL_DIR"
echo "📊 Data directory: $DATA_DIR"
echo "📝 Logs directory: $LOGS_DIR" 