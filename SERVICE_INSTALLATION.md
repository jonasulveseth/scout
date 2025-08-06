# ScoutAI Service Installation Guide

This guide explains how to install ScoutAI as a systemd service that runs automatically on system startup.

## 🚀 Quick Installation

### 1. Install as Service
```bash
# Run the installation script (requires sudo)
sudo ./install_service.sh
```

### 2. Manage the Service
```bash
# Use the service manager for easy operations
./service_manager.sh status
./service_manager.sh logs
./service_manager.sh restart
```

## 📋 What Gets Installed

### Services
- **scoutai** - Web interface (port 5000)
- **scoutai-api** - REST API server (port 8003)

### System User
- **scoutai** - Dedicated service user with restricted permissions

### Directories
- `/opt/scoutai/` - Application files
- `/opt/scoutai/data/` - Database and data files
- `/opt/scoutai/logs/` - Log files with rotation

## 🔧 Service Management

### Using the Service Manager (Recommended)
```bash
# Check service status
./service_manager.sh status

# Start services
./service_manager.sh start

# Stop services
./service_manager.sh stop

# Restart services
./service_manager.sh restart

# View logs
./service_manager.sh logs          # Web interface logs
./service_manager.sh logs-api      # API server logs
./service_manager.sh logs-all      # All logs

# Enable/disable auto-start
./service_manager.sh enable
./service_manager.sh disable

# Uninstall services
sudo ./service_manager.sh uninstall
```

### Using systemctl Directly
```bash
# Check status
sudo systemctl status scoutai scoutai-api

# Start services
sudo systemctl start scoutai scoutai-api

# Stop services
sudo systemctl stop scoutai scoutai-api

# Restart services
sudo systemctl restart scoutai scoutai-api

# View logs
sudo journalctl -u scoutai -f      # Web interface
sudo journalctl -u scoutai-api -f  # API server

# Enable/disable auto-start
sudo systemctl enable scoutai scoutai-api
sudo systemctl disable scoutai scoutai-api
```

## 🌐 Access Points

Once installed and running:
- **Web Interface**: http://localhost:5000
- **API Documentation**: http://localhost:8003/docs
- **API Health Check**: http://localhost:8003/health

## 📊 Monitoring

### Log Files
- `/opt/scoutai/logs/scoutai.log` - Web interface logs
- `/opt/scoutai/logs/scoutai_error.log` - Error logs
- `/opt/scoutai/logs/scoutai-api.log` - API server logs

### System Logs
```bash
# View all ScoutAI logs
sudo journalctl -u scoutai -u scoutai-api

# Follow logs in real-time
sudo journalctl -u scoutai -u scoutai-api -f
```

## 🔒 Security Features

### Service User
- Dedicated `scoutai` user with minimal privileges
- No shell access
- Restricted file system access

### Security Settings
- `NoNewPrivileges=true` - Prevents privilege escalation
- `PrivateTmp=true` - Private /tmp directory
- `ProtectSystem=strict` - Read-only system directories
- `ProtectHome=true` - Read-only home directories
- `ReadWritePaths` - Only specific directories writable

### Resource Limits
- File descriptor limit: 65536
- Process limit: 4096

## 🛠️ Troubleshooting

### Service Won't Start
```bash
# Check service status
sudo systemctl status scoutai

# View detailed logs
sudo journalctl -u scoutai -n 50

# Check file permissions
ls -la /opt/scoutai/
```

### Permission Issues
```bash
# Fix ownership
sudo chown -R scoutai:scoutai /opt/scoutai/

# Fix permissions
sudo chmod 755 /opt/scoutai/data /opt/scoutai/logs
```

### Python Environment Issues
```bash
# Recreate virtual environment
sudo -u scoutai python3 -m venv /opt/scoutai/venv
sudo -u scoutai /opt/scoutai/venv/bin/pip install -r /opt/scoutai/requirements.txt
```

### Port Conflicts
```bash
# Check what's using the ports
sudo netstat -tlnp | grep :5000
sudo netstat -tlnp | grep :8003

# Kill conflicting processes
sudo pkill -f "python.*web_interface.py"
sudo pkill -f "python.*main.py"
```

## 🔄 Updates

### Update the Service
```bash
# Stop services
sudo systemctl stop scoutai scoutai-api

# Copy new files
sudo cp -r . /opt/scoutai/

# Fix permissions
sudo chown -R scoutai:scoutai /opt/scoutai/

# Update dependencies
sudo -u scoutai /opt/scoutai/venv/bin/pip install -r /opt/scoutai/requirements.txt

# Start services
sudo systemctl start scoutai scoutai-api
```

### Update Service Files
```bash
# Copy new service files
sudo cp scoutai.service /etc/systemd/system/
sudo cp scoutai-api.service /etc/systemd/system/

# Reload systemd
sudo systemctl daemon-reload

# Restart services
sudo systemctl restart scoutai scoutai-api
```

## 🗑️ Uninstallation

### Remove Services
```bash
sudo ./service_manager.sh uninstall
```

### Remove All Files
```bash
# Remove installation directory
sudo rm -rf /opt/scoutai/

# Remove service user (optional)
sudo userdel -r scoutai
```

## 📝 Configuration

### Environment Variables
Create `/opt/scoutai/.env` for custom configuration:
```env
MAX_URLS=10
TIME_LIMIT_SECONDS=300
BRAIN_API_URL=http://127.0.0.1:8000
API_HOST=0.0.0.0
API_PORT=8003
```

### Database Location
- Default: `/opt/scoutai/data/scout.db`
- Configurable via `SCOUT_DB_PATH` environment variable

## 🔍 Health Checks

### Service Health
```bash
# Check if services are running
sudo systemctl is-active scoutai scoutai-api

# Check service health
curl http://localhost:5000/
curl http://localhost:8003/health
```

### Log Health
```bash
# Check log file sizes
ls -lh /opt/scoutai/logs/

# Check for errors
grep ERROR /opt/scoutai/logs/*.log
```

## 📞 Support

For issues with the service installation:
1. Check the logs: `sudo journalctl -u scoutai -u scoutai-api`
2. Verify file permissions: `ls -la /opt/scoutai/`
3. Test manually: `sudo -u scoutai /opt/scoutai/venv/bin/python /opt/scoutai/web_interface.py` 