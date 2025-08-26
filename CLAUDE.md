# WebPhone - Real-time Voice & Text Chat Application

A modern web-based phone application using WebRTC for peer-to-peer voice communication and real-time text messaging.

## Features

- **WebRTC Voice Chat**: High-quality peer-to-peer voice communication
- **Real-time Text Messaging**: Instant chat with WebSocket support
- **Auto Username Generation**: Random usernames assigned to new users
- **Room Management**: Support for up to 10 concurrent users per room
- **Responsive UI**: Modern, mobile-friendly interface
- **Reverse Proxy Ready**: Configured for Caddy reverse proxy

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
The app will run on http://localhost:5000

### 4. Configure Caddy (Optional)
```bash
caddy run
```
Access via configured domain/port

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

- WebRTC provides end-to-end encryption for voice
- SQLite database stores minimal user data
- No persistent user accounts or authentication
- CORS properly configured for development

## Browser Compatibility

- Chrome 60+ (recommended)
- Firefox 55+
- Safari 11+
- Edge 79+

## Troubleshooting

### Common Issues

1. **Microphone not working**: Check browser permissions
2. **Connection failed**: Verify port 5000 is available
3. **No audio**: Check WebRTC support and HTTPS requirements
4. **Database errors**: Run `python database.py` to reinitialize

### Debug Commands

```bash
# Check if port is in use
lsof -i :5000

# Test WebSocket connection
curl -X GET http://localhost:5000/api/users

# Verify database
sqlite3 chat.db ".tables"
```

## Performance

- Supports up to 10 concurrent users
- WebRTC reduces server bandwidth usage
- SQLite suitable for moderate chat history
- Memory usage scales with active connections

## Future Enhancements

- Room-based separation
- File sharing capabilities
- Video chat support
- User persistence
- Mobile app versions