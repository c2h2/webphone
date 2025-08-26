#!/usr/bin/env python3
"""
WebPhone Client Configuration Example
Copy this file to config.py and modify as needed.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class ClientConfig:
    """Configuration for WebPhone client"""
    
    # Server connection  
    server_url: str = "https://localhost"  # HTTPS required for WebRTC
    username: Optional[str] = None  # Auto-generated if None
    
    # SSL/TLS settings
    ssl_verify: bool = False  # Set to True in production with valid certs
    ssl_cert_path: Optional[str] = None  # Path to SSL certificate
    ssl_key_path: Optional[str] = None   # Path to SSL private key
    
    # Connection behavior
    auto_reconnect: bool = True
    reconnect_interval: int = 5  # seconds
    connection_timeout: int = 10  # seconds
    
    # Audio settings
    audio_sample_rate: int = 48000  # Hz
    audio_channels: int = 1  # Mono
    audio_chunk_size: int = 1024  # samples
    audio_device_input: Optional[int] = None  # Auto-select if None
    audio_device_output: Optional[int] = None  # Auto-select if None
    
    # Operational modes
    daemon_mode: bool = False
    verbose_logging: bool = False
    log_file: Optional[str] = None  # Log to file if specified
    
    # WebRTC settings
    webrtc_ice_servers: list = None  # Use default STUN servers if None
    webrtc_audio_codec: str = "opus"  # Audio codec preference
    
    # Advanced settings
    max_reconnect_attempts: int = -1  # -1 for unlimited
    heartbeat_interval: int = 30  # seconds
    
    def __post_init__(self):
        """Initialize default values after creation"""
        if self.webrtc_ice_servers is None:
            self.webrtc_ice_servers = [
                {"urls": "stun:stun.l.google.com:19302"},
                {"urls": "stun:stun1.l.google.com:19302"}
            ]

# Example configurations for different use cases

# Local development configuration (HTTPS with self-signed cert)
LOCAL_CONFIG = ClientConfig(
    server_url="https://localhost",
    username="DevClient",
    verbose_logging=True,
    auto_reconnect=True,
    ssl_verify=False  # Accept self-signed certificates in dev
)

# Production daemon configuration
DAEMON_CONFIG = ClientConfig(
    server_url="https://your-webphone-server.com",
    username="AlwaysOnClient",
    daemon_mode=True,
    auto_reconnect=True,
    reconnect_interval=10,
    log_file="/var/log/webphone-client.log",
    heartbeat_interval=60
)

# Remote server configuration
REMOTE_CONFIG = ClientConfig(
    server_url="https://192.168.1.100",
    username="RemoteClient",
    auto_reconnect=True,
    reconnect_interval=15,
    connection_timeout=20,
    ssl_verify=False  # For self-signed certs, set to True for CA-signed
)

# High-quality audio configuration
HQ_AUDIO_CONFIG = ClientConfig(
    server_url="https://localhost",
    audio_sample_rate=48000,
    audio_channels=1,
    audio_chunk_size=512,  # Smaller chunks for lower latency
    webrtc_audio_codec="opus",
    ssl_verify=False  # For development
)

# Modem integration configuration (future use)
MODEM_CONFIG = ClientConfig(
    server_url="https://localhost",
    username="ModemGateway",
    daemon_mode=True,
    auto_reconnect=True,
    audio_sample_rate=8000,  # Phone quality
    audio_channels=1,
    ssl_verify=False,  # For development
    # Additional modem-specific settings would go here
    # serial_port="/dev/ttyUSB0",
    # modem_baud_rate=115200,
    # dtmf_detection=True
)

def get_config(config_name: str = "default") -> ClientConfig:
    """Get configuration by name"""
    configs = {
        "default": ClientConfig(),
        "local": LOCAL_CONFIG,
        "daemon": DAEMON_CONFIG,
        "remote": REMOTE_CONFIG,
        "hq": HQ_AUDIO_CONFIG,
        "modem": MODEM_CONFIG
    }
    
    return configs.get(config_name, ClientConfig())