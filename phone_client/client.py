#!/usr/bin/env python3
"""
WebPhone Standalone Client
A standalone client that connects to the WebPhone server without a web browser.
Supports voice communication using WebRTC and real-time messaging.
"""

import asyncio
import logging
import json
import signal
import sys
import time
from typing import Optional, Dict, Any
from dataclasses import dataclass
import argparse

import socketio
import sounddevice as sd
import numpy as np
from aiortc import RTCPeerConnection, RTCSessionDescription, RTCIceCandidate
from aiortc.contrib.media import MediaPlayer, MediaRecorder
from aiortc.rtcrtpsender import RTCRtpSender
import requests
import ssl

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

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
    ssl_verify: bool = False  # Set to False for self-signed certificates in dev
    ssl_cert_path: Optional[str] = None
    ssl_key_path: Optional[str] = None

class AudioHandler:
    """Handle audio input and output"""
    
    def __init__(self, config: ClientConfig):
        self.config = config
        self.input_stream = None
        self.output_stream = None
        self.audio_queue = asyncio.Queue()
        self.is_recording = False
        
    def start_audio_capture(self):
        """Start capturing audio from microphone"""
        try:
            self.input_stream = sd.InputStream(
                samplerate=self.config.audio_sample_rate,
                channels=self.config.audio_channels,
                dtype=np.float32,
                blocksize=self.config.audio_chunk_size,
                callback=self._audio_callback
            )
            self.input_stream.start()
            self.is_recording = True
            logger.info("Audio capture started")
        except Exception as e:
            logger.error(f"Failed to start audio capture: {e}")
    
    def stop_audio_capture(self):
        """Stop capturing audio"""
        if self.input_stream:
            self.input_stream.stop()
            self.input_stream.close()
            self.input_stream = None
        self.is_recording = False
        logger.info("Audio capture stopped")
    
    def _audio_callback(self, indata, frames, time, status):
        """Callback for audio input"""
        if status:
            logger.warning(f"Audio input status: {status}")
        
        # Put audio data in queue for WebRTC
        try:
            self.audio_queue.put_nowait(indata.copy())
        except asyncio.QueueFull:
            logger.warning("Audio queue full, dropping frame")

class WebRTCHandler:
    """Handle WebRTC peer connections"""
    
    def __init__(self, socket_client, audio_handler: AudioHandler):
        self.socket_client = socket_client
        self.audio_handler = audio_handler
        self.peer_connections: Dict[str, RTCPeerConnection] = {}
        
    async def create_peer_connection(self, user_id: str) -> RTCPeerConnection:
        """Create a new WebRTC peer connection"""
        pc = RTCPeerConnection()
        self.peer_connections[user_id] = pc
        
        @pc.on("connectionstatechange")
        async def on_connectionstatechange():
            logger.info(f"Connection state for {user_id}: {pc.connectionState}")
            if pc.connectionState == "closed":
                self.peer_connections.pop(user_id, None)
        
        @pc.on("track")
        def on_track(track):
            logger.info(f"Received track from {user_id}: {track.kind}")
            if track.kind == "audio":
                # Handle incoming audio
                asyncio.create_task(self._handle_incoming_audio(track))
        
        return pc
    
    async def _handle_incoming_audio(self, track):
        """Handle incoming audio from peer"""
        try:
            while True:
                frame = await track.recv()
                # Convert frame to numpy array and play
                # This is a simplified version - you might need more processing
                audio_data = np.frombuffer(frame.to_ndarray(), dtype=np.float32)
                # Play audio (you can implement audio output here)
                logger.debug(f"Received audio frame: {len(audio_data)} samples")
        except Exception as e:
            logger.error(f"Error handling incoming audio: {e}")
    
    async def create_offer(self, user_id: str):
        """Create WebRTC offer for a user"""
        try:
            pc = await self.create_peer_connection(user_id)
            
            # Add local audio track
            # For now, we'll create a simple audio track
            # In a full implementation, you'd connect this to the microphone
            
            offer = await pc.createOffer()
            await pc.setLocalDescription(offer)
            
            # Send offer via WebSocket
            await self.socket_client.emit('webrtc_offer', {
                'target': user_id,
                'offer': {
                    'type': offer.type,
                    'sdp': offer.sdp
                }
            })
            
            logger.info(f"Sent WebRTC offer to {user_id}")
        except Exception as e:
            logger.error(f"Failed to create offer for {user_id}: {e}")
    
    async def handle_offer(self, data: Dict[str, Any]):
        """Handle incoming WebRTC offer"""
        try:
            user_id = data['from']
            offer = data['offer']
            
            pc = await self.create_peer_connection(user_id)
            await pc.setRemoteDescription(RTCSessionDescription(
                sdp=offer['sdp'],
                type=offer['type']
            ))
            
            answer = await pc.createAnswer()
            await pc.setLocalDescription(answer)
            
            # Send answer via WebSocket
            await self.socket_client.emit('webrtc_answer', {
                'target': user_id,
                'answer': {
                    'type': answer.type,
                    'sdp': answer.sdp
                }
            })
            
            logger.info(f"Sent WebRTC answer to {user_id}")
        except Exception as e:
            logger.error(f"Failed to handle offer from {data.get('from', 'unknown')}: {e}")
    
    async def handle_answer(self, data: Dict[str, Any]):
        """Handle incoming WebRTC answer"""
        try:
            user_id = data['from']
            answer = data['answer']
            
            pc = self.peer_connections.get(user_id)
            if pc:
                await pc.setRemoteDescription(RTCSessionDescription(
                    sdp=answer['sdp'],
                    type=answer['type']
                ))
                logger.info(f"Received WebRTC answer from {user_id}")
            else:
                logger.warning(f"No peer connection found for {user_id}")
        except Exception as e:
            logger.error(f"Failed to handle answer from {data.get('from', 'unknown')}: {e}")
    
    async def handle_ice_candidate(self, data: Dict[str, Any]):
        """Handle incoming ICE candidate"""
        try:
            user_id = data['from']
            candidate = data['candidate']
            
            pc = self.peer_connections.get(user_id)
            if pc and candidate:
                ice_candidate = RTCIceCandidate(
                    candidate=candidate['candidate'],
                    sdpMid=candidate.get('sdpMid'),
                    sdpMLineIndex=candidate.get('sdpMLineIndex')
                )
                await pc.addIceCandidate(ice_candidate)
                logger.debug(f"Added ICE candidate from {user_id}")
        except Exception as e:
            logger.error(f"Failed to handle ICE candidate from {data.get('from', 'unknown')}: {e}")

class WebPhoneClient:
    """Main WebPhone client class"""
    
    def __init__(self, config: ClientConfig):
        self.config = config
        self.sio = socketio.AsyncClient()
        self.audio_handler = AudioHandler(config)
        self.webrtc_handler = WebRTCHandler(self.sio, self.audio_handler)
        self.connected = False
        self.running = True
        self.users = []
        
        self._setup_socket_handlers()
        self._setup_signal_handlers()
    
    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            logger.info("Received shutdown signal")
            self.running = False
            asyncio.create_task(self.disconnect())
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def _setup_socket_handlers(self):
        """Setup Socket.IO event handlers"""
        
        @self.sio.event
        async def connect():
            logger.info("Connected to WebPhone server")
            self.connected = True
            
            # Join the room
            if self.config.username:
                await self.sio.emit('join_room', {'username': self.config.username})
            else:
                # Get a username from the server
                try:
                    # Configure requests session for SSL
                    session = requests.Session()
                    if self.config.server_url.startswith('https') and not self.config.ssl_verify:
                        session.verify = False
                        requests.packages.urllib3.disable_warnings()
                    
                    response = session.get(f"{self.config.server_url}/api/join")
                    if response.status_code == 200:
                        data = response.json()
                        self.config.username = data.get('username')
                        logger.info(f"Assigned username: {self.config.username}")
                        await self.sio.emit('join_room', {'username': self.config.username})
                except Exception as e:
                    logger.error(f"Failed to get username: {e}")
        
        @self.sio.event
        async def disconnect():
            logger.info("Disconnected from WebPhone server")
            self.connected = False
            self.audio_handler.stop_audio_capture()
        
        @self.sio.event
        async def user_joined(data):
            username = data.get('username')
            logger.info(f"User joined: {username}")
            if username not in self.users:
                self.users.append(username)
        
        @self.sio.event
        async def user_left(data):
            username = data.get('username')
            logger.info(f"User left: {username}")
            if username in self.users:
                self.users.remove(username)
        
        @self.sio.event
        async def users_list(data):
            self.users = data.get('users', [])
            logger.info(f"Current users: {self.users}")
        
        @self.sio.event
        async def message(data):
            logger.info(f"Message from {data.get('username', 'Unknown')}: {data.get('message', '')}")
        
        @self.sio.event
        async def webrtc_offer(data):
            await self.webrtc_handler.handle_offer(data)
        
        @self.sio.event
        async def webrtc_answer(data):
            await self.webrtc_handler.handle_answer(data)
        
        @self.sio.event
        async def webrtc_ice(data):
            await self.webrtc_handler.handle_ice_candidate(data)
    
    async def connect_to_server(self):
        """Connect to the WebPhone server"""
        try:
            # Configure SSL context for WebSocket connection
            ssl_context = None
            if self.config.server_url.startswith('https'):
                ssl_context = ssl.create_default_context()
                if not self.config.ssl_verify:
                    ssl_context.check_hostname = False
                    ssl_context.verify_mode = ssl.CERT_NONE
                    logger.warning("SSL certificate verification disabled")
                elif self.config.ssl_cert_path:
                    ssl_context.load_cert_chain(self.config.ssl_cert_path, self.config.ssl_key_path)
            
            await self.sio.connect(
                self.config.server_url, 
                transports=['websocket'],
                ssl_context=ssl_context
            )
            self.audio_handler.start_audio_capture()
            return True
        except Exception as e:
            logger.error(f"Failed to connect to server: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from the server"""
        self.running = False
        self.audio_handler.stop_audio_capture()
        if self.sio.connected:
            await self.sio.disconnect()
    
    async def send_message(self, message: str):
        """Send a text message"""
        if self.connected:
            await self.sio.emit('message', {
                'username': self.config.username,
                'message': message
            })
    
    async def start_voice_call(self, target_user: str):
        """Initiate a voice call with another user"""
        if self.connected and target_user in self.users:
            await self.webrtc_handler.create_offer(target_user)
        else:
            logger.warning(f"Cannot start call with {target_user}")
    
    async def run(self):
        """Main run loop"""
        logger.info("Starting WebPhone client...")
        
        while self.running:
            if not self.connected:
                logger.info("Attempting to connect...")
                if await self.connect_to_server():
                    logger.info("Connected successfully")
                else:
                    if self.config.auto_reconnect:
                        logger.info(f"Connection failed, retrying in {self.config.reconnect_interval} seconds...")
                        await asyncio.sleep(self.config.reconnect_interval)
                        continue
                    else:
                        break
            
            try:
                # Keep the client running
                await asyncio.sleep(1)
                
                # In daemon mode, just keep running
                if self.config.daemon_mode:
                    continue
                    
            except KeyboardInterrupt:
                logger.info("Keyboard interrupt received")
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                if self.config.auto_reconnect:
                    await asyncio.sleep(self.config.reconnect_interval)
                else:
                    break
        
        await self.disconnect()
        logger.info("WebPhone client stopped")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="WebPhone Standalone Client")
    parser.add_argument("--server", default="https://localhost", help="Server URL")
    parser.add_argument("--username", help="Username (auto-generated if not provided)")
    parser.add_argument("--no-reconnect", action="store_true", help="Disable auto-reconnect")
    parser.add_argument("--reconnect-interval", type=int, default=5, help="Reconnect interval in seconds")
    parser.add_argument("--daemon", action="store_true", help="Run in daemon mode")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    parser.add_argument("--ssl-verify", action="store_true", help="Verify SSL certificates")
    parser.add_argument("--ssl-cert", help="Path to SSL certificate file")
    parser.add_argument("--ssl-key", help="Path to SSL private key file")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    config = ClientConfig(
        server_url=args.server,
        username=args.username,
        auto_reconnect=not args.no_reconnect,
        reconnect_interval=args.reconnect_interval,
        daemon_mode=args.daemon,
        ssl_verify=args.ssl_verify,
        ssl_cert_path=args.ssl_cert,
        ssl_key_path=args.ssl_key
    )
    
    client = WebPhoneClient(config)
    
    try:
        asyncio.run(client.run())
    except KeyboardInterrupt:
        logger.info("Shutdown requested")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()