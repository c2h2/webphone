#!/bin/bash

# WebPhone Client Runner Script
# Simplified script to run the WebPhone client with common configurations

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"
PYTHON_CMD="$VENV_DIR/bin/python"
CLIENT_SCRIPT="$SCRIPT_DIR/client.py"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if virtual environment exists
check_venv() {
    if [ ! -d "$VENV_DIR" ]; then
        print_warning "Virtual environment not found at $VENV_DIR"
        print_status "Creating virtual environment..."
        python3 -m venv "$VENV_DIR"
        
        if [ $? -eq 0 ]; then
            print_success "Virtual environment created"
        else
            print_error "Failed to create virtual environment"
            exit 1
        fi
    fi
}

# Function to install dependencies
install_deps() {
    print_status "Installing/updating dependencies..."
    "$PYTHON_CMD" -m pip install --upgrade pip
    "$PYTHON_CMD" -m pip install -r "$SCRIPT_DIR/requirements.txt"
    
    if [ $? -eq 0 ]; then
        print_success "Dependencies installed successfully"
    else
        print_error "Failed to install dependencies"
        exit 1
    fi
}

# Function to check system dependencies
check_system_deps() {
    print_status "Checking system dependencies..."
    
    # Check if portaudio is available
    if ! ldconfig -p | grep -q portaudio; then
        print_warning "PortAudio library not found"
        print_status "Please install portaudio:"
        print_status "  Ubuntu/Debian: sudo apt install portaudio19-dev"
        print_status "  macOS: brew install portaudio"
    fi
}

# Function to test audio
test_audio() {
    print_status "Testing audio devices..."
    "$PYTHON_CMD" -c "
import sounddevice as sd
try:
    print('Available audio devices:')
    print(sd.query_devices())
    print('\nDefault input device:')
    print(sd.query_devices(kind='input'))
    print('\nDefault output device:')
    print(sd.query_devices(kind='output'))
except Exception as e:
    print(f'Error: {e}')
    print('Please check audio system configuration')
"
}

# Function to show usage
show_usage() {
    echo "WebPhone Client Runner"
    echo ""
    echo "Usage: $0 [command] [options]"
    echo ""
    echo "Commands:"
    echo "  setup              Setup virtual environment and install dependencies"
    echo "  run                Run the client (default)"
    echo "  daemon             Run in daemon mode"
    echo "  test-audio         Test audio devices"
    echo "  test-connection    Test server connection"
    echo "  status             Show client status"
    echo "  stop               Stop running daemon"
    echo "  logs               Show recent logs"
    echo ""
    echo "Options (for run/daemon commands):"
    echo "  --server URL       Server URL (default: http://localhost:5000)"
    echo "  --username NAME    Username"
    echo "  --verbose          Verbose logging"
    echo ""
    echo "Examples:"
    echo "  $0 setup"
    echo "  $0 run --server http://192.168.1.100:5000"
    echo "  $0 daemon --username MyClient"
    echo "  $0 test-audio"
}

# Main script logic
COMMAND="${1:-run}"
shift

case "$COMMAND" in
    "setup")
        print_status "Setting up WebPhone client..."
        check_system_deps
        check_venv
        install_deps
        print_success "Setup complete!"
        print_status "You can now run: $0 run"
        ;;
    
    "run")
        check_venv
        if [ ! -f "$PYTHON_CMD" ]; then
            print_error "Python not found in virtual environment"
            print_status "Please run: $0 setup"
            exit 1
        fi
        
        print_status "Starting WebPhone client..."
        exec "$PYTHON_CMD" "$CLIENT_SCRIPT" "$@"
        ;;
    
    "daemon")
        check_venv
        if [ ! -f "$PYTHON_CMD" ]; then
            print_error "Python not found in virtual environment"
            print_status "Please run: $0 setup"
            exit 1
        fi
        
        print_status "Starting WebPhone client in daemon mode..."
        exec "$PYTHON_CMD" "$CLIENT_SCRIPT" --daemon "$@"
        ;;
    
    "test-audio")
        check_venv
        test_audio
        ;;
    
    "test-connection")
        SERVER="${1:-http://localhost:5000}"
        print_status "Testing connection to $SERVER..."
        
        if command -v curl &> /dev/null; then
            curl -s "$SERVER/api/users" > /dev/null
            if [ $? -eq 0 ]; then
                print_success "Server is reachable"
            else
                print_error "Cannot connect to server"
                exit 1
            fi
        else
            print_warning "curl not available, cannot test connection"
        fi
        ;;
    
    "status")
        if pgrep -f "client.py" > /dev/null; then
            print_success "WebPhone client is running"
            print_status "PIDs: $(pgrep -f client.py | tr '\n' ' ')"
        else
            print_warning "WebPhone client is not running"
        fi
        ;;
    
    "stop")
        if pgrep -f "client.py" > /dev/null; then
            print_status "Stopping WebPhone client..."
            pkill -f "client.py"
            sleep 2
            if ! pgrep -f "client.py" > /dev/null; then
                print_success "WebPhone client stopped"
            else
                print_warning "Client may still be running, forcing shutdown..."
                pkill -9 -f "client.py"
            fi
        else
            print_warning "WebPhone client is not running"
        fi
        ;;
    
    "logs")
        if command -v journalctl &> /dev/null; then
            print_status "System logs for WebPhone client:"
            journalctl -u webphone-client -n 50 --no-pager
        else
            print_warning "Cannot access system logs (journalctl not available)"
            print_status "Check application output or daemon logs manually"
        fi
        ;;
    
    "help"|"--help"|"-h")
        show_usage
        ;;
    
    *)
        print_error "Unknown command: $COMMAND"
        show_usage
        exit 1
        ;;
esac