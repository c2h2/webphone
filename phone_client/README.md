# WebPhone Standalone Client

A standalone Python client that connects to the WebPhone server without requiring a web browser. Supports voice communication using WebRTC and real-time messaging.

## Features

- **Standalone Operation**: No web browser required
- **WebRTC Voice Chat**: High-quality peer-to-peer voice communication
- **Auto-Reconnect**: Automatically reconnects on connection loss
- **Always-On Mode**: Daemon mode for continuous operation
- **Cross-Platform Audio**: Works on Linux and macOS
- **Command Line Interface**: Easy to integrate with scripts and automation

## Prerequisites

### System Requirements
- Python 3.8 or higher
- Audio input/output devices (microphone and speakers)
- Network access to WebPhone server

### Linux Dependencies
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3-dev portaudio19-dev libffi-dev

# CentOS/RHEL/Fedora
sudo dnf install python3-devel portaudio-devel libffi-devel
```

### macOS Dependencies
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install portaudio libffi
```

## Installation

1. **Create virtual environment (recommended)**:
```bash
cd phone_client
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
```

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Make client executable**:
```bash
chmod +x client.py
```

## Usage

### Basic Usage
```bash
# Connect to local WebPhone server (HTTPS)
python3 client.py

# Connect to remote server (HTTPS)
python3 client.py --server https://your-server.com

# Specify username
python3 client.py --username "MyClient"

# Connect with SSL verification disabled (for self-signed certificates)
python3 client.py --server https://localhost

# Connect with SSL certificate verification enabled
python3 client.py --server https://your-domain.com --ssl-verify
```

### Daemon Mode (Always-On)
```bash
# Run in background daemon mode
python3 client.py --daemon

# Run as daemon with custom server
python3 client.py --daemon --server http://remote-server.com:5000

# Run as daemon with no auto-reconnect
python3 client.py --daemon --no-reconnect
```

### Command Line Options
```bash
python3 client.py --help

Options:
  --server URL              Server URL (default: https://localhost)
  --username NAME           Username (auto-generated if not provided)
  --no-reconnect           Disable auto-reconnect
  --reconnect-interval SEC  Reconnect interval in seconds (default: 5)
  --daemon                 Run in daemon mode
  --verbose                Enable verbose logging
  --ssl-verify             Enable SSL certificate verification
  --ssl-cert PATH          Path to SSL certificate file
  --ssl-key PATH           Path to SSL private key file
```

## Configuration

The client can be configured via command line arguments or by modifying the `ClientConfig` class in `client.py`:

```python
@dataclass
class ClientConfig:
    server_url: str = "https://localhost"
    username: Optional[str] = None
    auto_reconnect: bool = True
    reconnect_interval: int = 5
    audio_sample_rate: int = 48000
    audio_channels: int = 1
    audio_chunk_size: int = 1024
    daemon_mode: bool = False
    ssl_verify: bool = False  # Set to True for production
    ssl_cert_path: Optional[str] = None
    ssl_key_path: Optional[str] = None
```

## Running as System Service

### Linux (systemd)

Create a service file `/etc/systemd/system/webphone-client.service`:

```ini
[Unit]
Description=WebPhone Client
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/phone_client
Environment=PATH=/path/to/phone_client/venv/bin
ExecStart=/path/to/phone_client/venv/bin/python client.py --daemon --server https://your-server.com --ssl-verify
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl enable webphone-client
sudo systemctl start webphone-client
sudo systemctl status webphone-client
```

### macOS (launchd)

Create a plist file `~/Library/LaunchAgents/com.webphone.client.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.webphone.client</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/phone_client/venv/bin/python</string>
        <string>/path/to/phone_client/client.py</string>
        <string>--daemon</string>
        <string>--server</string>
        <string>https://your-server.com</string>
        <string>--ssl-verify</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>WorkingDirectory</key>
    <string>/path/to/phone_client</string>
</dict>
</plist>
```

Load the service:
```bash
launchctl load ~/Library/LaunchAgents/com.webphone.client.plist
```

## HTTPS and SSL Configuration

### Why HTTPS is Required

WebRTC requires HTTPS for security reasons:
- Modern browsers block microphone access over HTTP
- WebRTC peer connections require secure contexts
- Cross-origin security policies enforce HTTPS

### Development Setup (Self-Signed Certificates)

For local development, the WebPhone server uses self-signed certificates:

```bash
# Connect with SSL verification disabled (default for development)
python3 client.py --server https://localhost

# Or explicitly disable SSL verification
python3 client.py --server https://localhost
```

**Note**: Browsers will show security warnings for self-signed certificates. You can accept these warnings for development.

### Production Setup (Valid SSL Certificates)

For production environments with valid SSL certificates:

```bash
# Connect with SSL verification enabled
python3 client.py --server https://your-domain.com --ssl-verify

# With custom certificate files
python3 client.py --server https://your-domain.com --ssl-cert /path/to/cert.pem --ssl-key /path/to/key.pem
```

### Certificate Management

The WebPhone server (Caddy) automatically handles:
- Self-signed certificates for localhost/127.0.0.1
- Let's Encrypt certificates for valid domains
- HTTP to HTTPS redirects

### Troubleshooting SSL Issues

1. **Certificate verification failed**:
   ```bash
   # Disable SSL verification for self-signed certificates
   python3 client.py --ssl-verify=false
   ```

2. **Connection refused**:
   - Ensure the server is running with HTTPS enabled
   - Check that port 443 (HTTPS) is accessible
   - Verify Caddy configuration

3. **WebSocket connection issues**:
   - Ensure WSS (secure WebSocket) is used for HTTPS servers
   - Check firewall settings for port 443

## Audio Configuration

### Test Audio Devices
```bash
# List available audio devices
python3 -c "import sounddevice as sd; print(sd.query_devices())"

# Test microphone
python3 -c "import sounddevice as sd; import numpy as np; print('Recording...'); rec = sd.rec(int(5 * 48000), samplerate=48000, channels=1); sd.wait(); print('Done')"
```

### Audio Permissions (macOS)
On macOS, grant microphone access to Terminal or your Python environment:
1. System Preferences → Security & Privacy → Privacy → Microphone
2. Add Terminal.app or Python executable

## Troubleshooting

### Common Issues

1. **Audio not working**:
   - Check microphone permissions
   - Verify audio devices: `python3 -c "import sounddevice as sd; print(sd.query_devices())"`
   - Test with different sample rates

2. **Connection failed**:
   - Verify server is running: `curl http://localhost:5000/api/users`
   - Check firewall settings
   - Ensure WebSocket support

3. **WebRTC connection issues**:
   - Check NAT/firewall configuration
   - Verify STUN/TURN server settings
   - Enable verbose logging: `--verbose`

4. **Dependency installation errors**:
   - Install system audio libraries (portaudio)
   - Update pip: `pip install --upgrade pip`
   - Try installing dependencies individually

### Debug Commands

```bash
# Test server connection
curl -X GET http://localhost:5000/api/users

# Check audio devices
python3 -c "import sounddevice as sd; print(sd.query_devices())"

# Run with verbose logging
python3 client.py --verbose

# Test WebSocket connection
python3 -c "import socketio; sio = socketio.Client(); sio.connect('http://localhost:5000'); print('Connected')"
```

## Integration with Modem Module

This client is designed to be extended for modem integration. Future enhancements will include:

- Serial interface for modem communication
- AT command processing
- DTMF tone generation/detection
- Call routing and forwarding
- SMS integration

## Development

### Project Structure
```
phone_client/
├── client.py          # Main client application
├── requirements.txt   # Python dependencies
└── README.md         # This documentation
```

### Adding Features

The client is modular and can be extended:

- `AudioHandler`: Modify for different audio sources/sinks
- `WebRTCHandler`: Extend for additional WebRTC features
- `WebPhoneClient`: Add new communication protocols

### Testing
```bash
# Run client in test mode
python3 client.py --verbose --no-reconnect

# Run multiple clients for testing
python3 client.py --username "Client1" &
python3 client.py --username "Client2" &
```

## License

This project follows the same license as the main WebPhone application.