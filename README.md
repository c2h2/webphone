# WebPhone 🎙️

A real-time web-based phone application with WebRTC voice chat and text messaging.

## Quick Start

### 1. Clone and Setup
```bash
git clone <your-repo-url>
cd webphone
```

### 2. Run the Application
```bash
# Option 1: Use the startup script (recommended)
./start.sh

# Option 2: Manual setup
pip3 install -r requirements.txt
python3 database.py init
python3 app.py
```

### 3. Access the Application
Open your browser and go to: **http://localhost:5000**

## Features ✨

- 🎤 **WebRTC Voice Chat** - High-quality peer-to-peer voice communication
- 💬 **Real-time Messaging** - Instant text chat with WebSocket
- 👤 **Auto Usernames** - Randomly generated usernames for new users
- 👥 **Multi-user Support** - Up to 10 users per chat room
- 📱 **Responsive Design** - Works on desktop and mobile devices
- 🔧 **Easy Setup** - One-click startup with automatic dependencies

## Technology Stack 🛠️

- **Backend:** Flask + Socket.IO + SQLite3
- **Frontend:** HTML5 + CSS3 + JavaScript + WebRTC
- **Proxy:** Caddy (optional)

## Browser Requirements 🌐

- Chrome 60+ (recommended)
- Firefox 55+
- Safari 11+
- Edge 79+

## File Structure 📁

```
webphone/
├── app.py              # Main Flask application
├── database.py         # Database management
├── start.sh           # Startup script
├── requirements.txt    # Python dependencies
├── Caddyfile          # Caddy proxy config
├── CLAUDE.md          # Detailed documentation
├── static/
│   ├── css/style.css  # Application styles
│   └── js/
│       ├── webrtc.js  # WebRTC implementation
│       └── chat.js    # Chat functionality
└── templates/
    └── index.html     # Main UI template
```

## Production Deployment 🚀

### With Caddy Reverse Proxy
```bash
# Install Caddy (if not installed)
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/caddy-stable-archive-keyring.gpg] https://dl.cloudsmith.io/public/caddy/stable/deb/debian any-version main" | sudo tee /etc/apt/sources.list.d/caddy-stable.list
sudo apt update
sudo apt install caddy

# Start WebPhone
./start.sh

# In another terminal, start Caddy
caddy run
```

### Manual Production Setup
```bash
# Install production dependencies
pip3 install gunicorn

# Run with Gunicorn
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 app:app
```

## Troubleshooting 🔧

### Common Issues

**Microphone not working:**
- Check browser permissions for microphone access
- Ensure HTTPS for production (required for WebRTC)

**Connection failed:**
- Verify port 5000 is available: `lsof -i :5000`
- Check firewall settings

**Database errors:**
- Reinitialize: `python3 database.py reset`

### Useful Commands

```bash
# Check application status
python3 database.py stats

# Backup database
python3 database.py backup

# Clean old data
python3 database.py cleanup 7  # Remove data older than 7 days

# Reset everything
python3 database.py reset
```

## Contributing 🤝

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License 📄

MIT License - see LICENSE file for details

## Support 💬

For issues and questions, please check the [CLAUDE.md](CLAUDE.md) file for detailed documentation and troubleshooting steps.

---

**Made with ❤️ using Claude Code**