# WebPhone - Real-time Voice & Text Chat Application

A modern web-based phone application using WebRTC for peer-to-peer voice communication and real-time text messaging.

## Features

- **WebRTC Voice Chat**: High-quality peer-to-peer voice communication
- **Real-time Text Messaging**: Instant chat with WebSocket support
- **Auto Username Generation**: Random usernames assigned to new users
- **Room Management**: Support for up to 10 concurrent users per room
- **Responsive UI**: Modern, mobile-friendly interface
- **HTTPS Security**: Full HTTPS support with automatic certificate management
- **Reverse Proxy Ready**: Configured for Caddy reverse proxy with SSL/TLS

## Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Browser   │────│    Caddy    │────│    Flask    │
│  (WebRTC)   │    │   (Proxy)   │    │  (Port 5000)│
└─────────────┘    └─────────────┘    └─────────────┘
                                              │
                                      ┌─────────────┐
                                      │   SQLite3   │
                                      │ (Chat/Users)│
                                      └─────────────┘
```

## Technology Stack

- **Backend**: Flask + Flask-SocketIO
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Real-time**: WebSocket via Socket.IO
- **Database**: SQLite3
- **WebRTC**: Native browser APIs
- **Proxy**: Caddy reverse proxy

## Project Structure

```
webphone/
├── CLAUDE.md               # This documentation
├── requirements.txt        # Python dependencies
├── Caddyfile              # Caddy proxy configuration
├── app.py                 # Flask application
├── database.py            # SQLite database setup
├── static/
│   ├── css/
│   │   └── style.css      # UI styles
│   └── js/
│       ├── webrtc.js      # WebRTC implementation
│       └── chat.js        # Chat functionality
└── templates/
    └── index.html         # Main application page
```

## Setup Instructions

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
python database.py
```

### 3. Run Flask Application
```bash
python app.py
```
The app will run on http://localhost:5000 (backend) with HTTPS frontend via Caddy

### 4. Configure and Run Caddy (HTTPS Required for WebRTC)
```bash
caddy run
```
Access via https://localhost (HTTPS with self-signed certificate)

**Important**: WebRTC requires HTTPS for microphone access. The Caddyfile is configured to:
- Automatically generate self-signed certificates for localhost/127.0.0.1
- Redirect HTTP traffic to HTTPS
- Enable secure WebSocket (WSS) connections
- Set proper security headers for WebRTC

**First-time setup**: Your browser will show a security warning for the self-signed certificate. Click "Advanced" and "Proceed to localhost" to accept it.

## API Endpoints

### HTTP Routes
- `GET /` - Main application page
- `GET /api/join` - Join chat room (generates username)
- `GET /api/users` - Get current users list

### WebSocket Events
- `join_room` - User joins the chat room
- `leave_room` - User leaves the chat room
- `message` - Send/receive text messages
- `webrtc_offer` - WebRTC offer signaling
- `webrtc_answer` - WebRTC answer signaling
- `webrtc_ice` - ICE candidate exchange

## Usage

1. Open the application in Chrome/Firefox
2. Automatically receive a random username
3. Start voice chat by clicking the microphone button
4. Send text messages using the chat input
5. Multiple users (max 10) can join the same room

## Development Commands

### Run Development Server
```bash
python app.py
```

### Test Database Connection
```bash
python -c "from database import init_db; init_db(); print('Database initialized')"
```

### Check Requirements
```bash
pip freeze > requirements.txt
```

## Security Considerations

- **HTTPS Required**: WebRTC requires HTTPS for microphone access and secure connections
- **SSL/TLS Encryption**: All communication encrypted via HTTPS/WSS
- **Certificate Management**: Caddy automatically handles SSL certificates
  - Self-signed certificates for localhost development
  - Let's Encrypt certificates for production domains
- **WebRTC Security**: End-to-end encryption for voice communication
- **Database Security**: SQLite database stores minimal user data
- **No Authentication**: No persistent user accounts (by design)
- **CORS Configuration**: Properly configured for secure cross-origin requests

## Browser Compatibility

- Chrome 60+ (recommended)
- Firefox 55+
- Safari 11+
- Edge 79+

## Troubleshooting

### Common Issues

1. **Microphone not working**: Check browser permissions
2. **Connection failed**: Verify port 5000 is available
3. **No audio**: 
   - Ensure HTTPS is enabled (required for microphone access)
   - Check WebRTC support and browser permissions
   - Verify SSL certificate acceptance
4. **Database errors**: Run `python database.py` to reinitialize

### Debug Commands

```bash
# Check if ports are in use
lsof -i :5000  # Flask backend
lsof -i :80    # HTTP redirect
lsof -i :443   # HTTPS

# Test API connection (HTTPS)
curl -k -X GET https://localhost/api/users

# Test HTTP to HTTPS redirect
curl -I http://localhost

# Verify database
sqlite3 chat.db ".tables"

# Test SSL certificate
openssl s_client -connect localhost:443 -servername localhost
```

## Performance

- Supports up to 10 concurrent users
- WebRTC reduces server bandwidth usage
- SQLite suitable for moderate chat history
- Memory usage scales with active connections

## Phone Client (Standalone)

The `phone_client/` directory contains a standalone Python client that connects to the WebPhone server without requiring a web browser.

### Features
- Standalone operation with WebRTC support
- HTTPS/WSS connections for security
- SSL certificate handling for development and production
- Audio capture and playback
- Real-time messaging
- Daemon mode for always-on operation

### Quick Start
```bash
cd phone_client
pip install -r requirements.txt

# Connect to HTTPS server (default)
python3 client.py

# Connect with SSL verification disabled (for self-signed certs)
python3 client.py --server https://localhost

# Connect to production server with SSL verification
python3 client.py --server https://your-domain.com --ssl-verify
```

### SSL Configuration
- Development: Uses `ssl_verify=False` for self-signed certificates
- Production: Enable `--ssl-verify` for CA-signed certificates
- Custom certificates: Use `--ssl-cert` and `--ssl-key` options

See `phone_client/README.md` for detailed configuration and usage instructions.

## Future Enhancements

- Room-based separation
- File sharing capabilities
- Video chat support
- User persistence
- Mobile app versions
- Advanced modem integration for phone_client