#!/bin/bash

# ScoutAI Service Manager
# Easy commands to manage the ScoutAI systemd service

SERVICE_NAME="scoutai"
API_SERVICE_NAME="scoutai-api"

show_help() {
    echo "🔍 ScoutAI Service Manager"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
echo "  start     - Start the ScoutAI services (web + API)"
echo "  stop      - Stop the ScoutAI services"
echo "  restart   - Restart the ScoutAI services"
echo "  status    - Show services status"
echo "  logs      - Show web interface logs (follow mode)"
echo "  logs-api  - Show API server logs (follow mode)"
echo "  logs-all  - Show all service logs"
echo "  enable    - Enable services to start on boot"
echo "  disable   - Disable services from starting on boot"
echo "  install   - Install the services (requires sudo)"
echo "  uninstall - Uninstall the services (requires sudo)"
echo "  help      - Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 start"
    echo "  $0 status"
    echo "  $0 logs"
    echo "  sudo $0 install"
}

check_sudo() {
    if [[ $EUID -ne 0 ]]; then
        echo "❌ This command requires sudo privileges"
        exit 1
    fi
}

check_service_exists() {
    if ! systemctl list-unit-files | grep -q "^$SERVICE_NAME.service"; then
        echo "❌ Service $SERVICE_NAME is not installed"
        echo "Run: sudo $0 install"
        exit 1
    fi
}

case "$1" in
    start)
        check_service_exists
        echo "🚀 Starting ScoutAI services..."
        sudo systemctl start "$SERVICE_NAME" "$API_SERVICE_NAME"
        echo "✅ Services started"
        ;;
    stop)
        check_service_exists
        echo "🛑 Stopping ScoutAI services..."
        sudo systemctl stop "$SERVICE_NAME" "$API_SERVICE_NAME"
        echo "✅ Services stopped"
        ;;
    restart)
        check_service_exists
        echo "🔄 Restarting ScoutAI services..."
        sudo systemctl restart "$SERVICE_NAME" "$API_SERVICE_NAME"
        echo "✅ Services restarted"
        ;;
    status)
        check_service_exists
        echo "📊 ScoutAI Services Status:"
        echo "=== Web Interface ==="
        sudo systemctl status "$SERVICE_NAME" --no-pager
        echo ""
        echo "=== API Server ==="
        sudo systemctl status "$API_SERVICE_NAME" --no-pager
        ;;
    logs)
        check_service_exists
        echo "📝 Following ScoutAI web interface logs (Ctrl+C to stop):"
        sudo journalctl -u "$SERVICE_NAME" -f
        ;;
    logs-api)
        check_service_exists
        echo "📝 Following ScoutAI API server logs (Ctrl+C to stop):"
        sudo journalctl -u "$API_SERVICE_NAME" -f
        ;;
    logs-all)
        check_service_exists
        echo "📝 All ScoutAI service logs:"
        sudo journalctl -u "$SERVICE_NAME" --no-pager
        echo ""
        echo "=== API Server Logs ==="
        sudo journalctl -u "$API_SERVICE_NAME" --no-pager
        ;;
    enable)
        check_service_exists
        echo "✅ Enabling ScoutAI services to start on boot..."
        sudo systemctl enable "$SERVICE_NAME" "$API_SERVICE_NAME"
        echo "✅ Services enabled"
        ;;
    disable)
        check_service_exists
        echo "❌ Disabling ScoutAI services from starting on boot..."
        sudo systemctl disable "$SERVICE_NAME" "$API_SERVICE_NAME"
        echo "✅ Services disabled"
        ;;
    install)
        check_sudo
        echo "🚀 Installing ScoutAI service..."
        if [ -f "install_service.sh" ]; then
            ./install_service.sh
        else
            echo "❌ install_service.sh not found in current directory"
            exit 1
        fi
        ;;
    uninstall)
        check_sudo
        echo "🗑️  Uninstalling ScoutAI services..."
        
        # Stop and disable services
        sudo systemctl stop "$SERVICE_NAME" "$API_SERVICE_NAME" 2>/dev/null || true
        sudo systemctl disable "$SERVICE_NAME" "$API_SERVICE_NAME" 2>/dev/null || true
        
        # Remove service files
        sudo rm -f "/etc/systemd/system/$SERVICE_NAME.service"
        sudo rm -f "/etc/systemd/system/$API_SERVICE_NAME.service"
        
        # Reload systemd
        sudo systemctl daemon-reload
        
        # Remove service user (optional - uncomment if you want to remove the user)
        # sudo userdel -r scoutai 2>/dev/null || true
        
        echo "✅ Services uninstalled"
        echo "📁 Note: Installation directory /opt/scoutai still exists"
        echo "   Run 'sudo rm -rf /opt/scoutai' to remove completely"
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo "❌ Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac 