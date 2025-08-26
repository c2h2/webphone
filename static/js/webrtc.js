class WebRTCHandler {
    constructor(socket, username) {
        this.socket = socket;
        this.username = username;
        this.localStream = null;
        this.peerConnections = new Map();
        this.isAudioEnabled = false;
        this.isSpeakerEnabled = true;
        
        this.config = {
            iceServers: [
                { urls: 'stun:stun.l.google.com:19302' },
                { urls: 'stun:stun1.l.google.com:19302' },
                { urls: 'stun:stun2.l.google.com:19302' },
            ]
        };
        
        this.setupEventListeners();
        this.setupSocketEvents();
    }
    
    setupEventListeners() {
        const micBtn = document.getElementById('micBtn');
        const speakerBtn = document.getElementById('speakerBtn');
        
        micBtn.addEventListener('click', () => {
            this.toggleMicrophone();
        });
        
        speakerBtn.addEventListener('click', () => {
            this.toggleSpeaker();
        });
    }
    
    setupSocketEvents() {
        this.socket.on('user_joined', (data) => {
            if (data.username !== this.username) {
                this.handleUserJoined(data.username);
            }
        });
        
        this.socket.on('user_left', (data) => {
            if (data.username !== this.username) {
                this.handleUserLeft(data.username);
            }
        });
        
        this.socket.on('webrtc_offer', (data) => {
            this.handleOffer(data);
        });
        
        this.socket.on('webrtc_answer', (data) => {
            this.handleAnswer(data);
        });
        
        this.socket.on('webrtc_ice', (data) => {
            this.handleIceCandidate(data);
        });
    }
    
    async requestMicrophone() {
        try {
            this.localStream = await navigator.mediaDevices.getUserMedia({
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    autoGainControl: true,
                    channelCount: 1,
                    sampleRate: 48000
                },
                video: false
            });
            
            const localAudio = document.getElementById('localAudio');
            localAudio.srcObject = this.localStream;
            
            this.isAudioEnabled = true;
            this.updateMicrophoneButton();
            this.updateVoiceStatus('Microphone ready');
            
            this.connectToExistingUsers();
            
            return true;
            
        } catch (error) {
            console.error('Error accessing microphone:', error);
            
            let errorMessage = 'Could not access microphone. ';
            if (error.name === 'NotAllowedError') {
                errorMessage += 'Permission denied. Please allow microphone access in your browser settings.';
            } else if (error.name === 'NotFoundError') {
                errorMessage += 'No microphone found. Please connect a microphone and try again.';
            } else {
                errorMessage += 'Please check your microphone settings and try again.';
            }
            
            this.showError(errorMessage);
            this.updateVoiceStatus('Microphone access failed');
            
            return false;
        }
    }
    
    async toggleMicrophone() {
        if (!this.localStream) {
            const success = await this.requestMicrophone();
            if (!success) return;
        }
        
        const audioTrack = this.localStream.getAudioTracks()[0];
        if (audioTrack) {
            audioTrack.enabled = !audioTrack.enabled;
            this.isAudioEnabled = audioTrack.enabled;
            this.updateMicrophoneButton();
            
            if (this.isAudioEnabled) {
                this.updateVoiceStatus('Microphone on');
                this.connectToExistingUsers();
            } else {
                this.updateVoiceStatus('Microphone off');
            }
        }
    }
    
    toggleSpeaker() {
        this.isSpeakerEnabled = !this.isSpeakerEnabled;
        this.updateSpeakerButton();
        
        const remoteAudio = document.getElementById('remoteAudio');
        remoteAudio.muted = !this.isSpeakerEnabled;
        
        this.updateVoiceStatus(this.isSpeakerEnabled ? 'Speaker on' : 'Speaker off');
    }
    
    updateMicrophoneButton() {
        const micBtn = document.getElementById('micBtn');
        const icon = micBtn.querySelector('i');
        
        if (this.isAudioEnabled) {
            micBtn.classList.add('active');
            icon.className = 'fas fa-microphone';
        } else {
            micBtn.classList.remove('active');
            icon.className = 'fas fa-microphone-slash';
        }
    }
    
    updateSpeakerButton() {
        const speakerBtn = document.getElementById('speakerBtn');
        const icon = speakerBtn.querySelector('i');
        
        if (this.isSpeakerEnabled) {
            speakerBtn.classList.add('active');
            icon.className = 'fas fa-volume-up';
        } else {
            speakerBtn.classList.remove('active');
            icon.className = 'fas fa-volume-mute';
        }
    }
    
    updateVoiceStatus(message) {
        const voiceStatus = document.getElementById('voiceStatus');
        const span = voiceStatus.querySelector('span');
        span.textContent = message;
        
        setTimeout(() => {
            if (span.textContent === message) {
                span.textContent = 'Voice chat ready';
            }
        }, 3000);
    }
    
    async connectToExistingUsers() {
        if (!this.localStream || !this.isAudioEnabled) return;
        
        try {
            const response = await fetch('/api/users');
            const data = await response.json();
            
            for (const user of data.users) {
                if (user !== this.username && !this.peerConnections.has(user)) {
                    await this.createPeerConnection(user, true);
                }
            }
        } catch (error) {
            console.error('Error connecting to existing users:', error);
        }
    }
    
    async handleUserJoined(username) {
        if (!this.localStream || !this.isAudioEnabled) return;
        
        setTimeout(async () => {
            if (!this.peerConnections.has(username)) {
                await this.createPeerConnection(username, false);
            }
        }, 1000);
    }
    
    handleUserLeft(username) {
        const peerConnection = this.peerConnections.get(username);
        if (peerConnection) {
            peerConnection.close();
            this.peerConnections.delete(username);
            console.log(`Closed peer connection with ${username}`);
        }
    }
    
    async createPeerConnection(username, shouldCreateOffer) {
        try {
            const peerConnection = new RTCPeerConnection(this.config);
            this.peerConnections.set(username, peerConnection);
            
            if (this.localStream) {
                this.localStream.getTracks().forEach(track => {
                    peerConnection.addTrack(track, this.localStream);
                });
            }
            
            peerConnection.onicecandidate = (event) => {
                if (event.candidate) {
                    this.socket.emit('webrtc_ice', {
                        target: username,
                        sender: this.username,
                        ice_candidate: event.candidate
                    });
                }
            };
            
            peerConnection.ontrack = (event) => {
                const remoteAudio = document.getElementById('remoteAudio');
                if (remoteAudio.srcObject) {
                    const stream = remoteAudio.srcObject;
                    event.streams[0].getTracks().forEach(track => {
                        stream.addTrack(track);
                    });
                } else {
                    remoteAudio.srcObject = event.streams[0];
                }
                remoteAudio.muted = !this.isSpeakerEnabled;
            };
            
            peerConnection.onconnectionstatechange = () => {
                console.log(`Peer connection with ${username}: ${peerConnection.connectionState}`);
                
                if (peerConnection.connectionState === 'connected') {
                    this.updateVoiceStatus(`Connected to ${username}`);
                } else if (peerConnection.connectionState === 'disconnected' || 
                          peerConnection.connectionState === 'failed') {
                    this.handleUserLeft(username);
                }
            };
            
            if (shouldCreateOffer) {
                const offer = await peerConnection.createOffer({
                    offerToReceiveAudio: true,
                    offerToReceiveVideo: false
                });
                
                await peerConnection.setLocalDescription(offer);
                
                this.socket.emit('webrtc_offer', {
                    target: username,
                    sender: this.username,
                    offer: offer
                });
            }
            
        } catch (error) {
            console.error(`Error creating peer connection with ${username}:`, error);
            this.peerConnections.delete(username);
        }
    }
    
    async handleOffer(data) {
        try {
            const { sender, offer } = data;
            
            if (!this.localStream || !this.isAudioEnabled) {
                console.log('Ignoring offer - microphone not active');
                return;
            }
            
            let peerConnection = this.peerConnections.get(sender);
            
            if (!peerConnection) {
                peerConnection = new RTCPeerConnection(this.config);
                this.peerConnections.set(sender, peerConnection);
                
                this.localStream.getTracks().forEach(track => {
                    peerConnection.addTrack(track, this.localStream);
                });
                
                peerConnection.onicecandidate = (event) => {
                    if (event.candidate) {
                        this.socket.emit('webrtc_ice', {
                            target: sender,
                            sender: this.username,
                            ice_candidate: event.candidate
                        });
                    }
                };
                
                peerConnection.ontrack = (event) => {
                    const remoteAudio = document.getElementById('remoteAudio');
                    if (remoteAudio.srcObject) {
                        const stream = remoteAudio.srcObject;
                        event.streams[0].getTracks().forEach(track => {
                            stream.addTrack(track);
                        });
                    } else {
                        remoteAudio.srcObject = event.streams[0];
                    }
                    remoteAudio.muted = !this.isSpeakerEnabled;
                };
                
                peerConnection.onconnectionstatechange = () => {
                    console.log(`Peer connection with ${sender}: ${peerConnection.connectionState}`);
                    
                    if (peerConnection.connectionState === 'connected') {
                        this.updateVoiceStatus(`Connected to ${sender}`);
                    } else if (peerConnection.connectionState === 'disconnected' || 
                              peerConnection.connectionState === 'failed') {
                        this.handleUserLeft(sender);
                    }
                };
            }
            
            await peerConnection.setRemoteDescription(new RTCSessionDescription(offer));
            
            const answer = await peerConnection.createAnswer();
            await peerConnection.setLocalDescription(answer);
            
            this.socket.emit('webrtc_answer', {
                target: sender,
                sender: this.username,
                answer: answer
            });
            
        } catch (error) {
            console.error('Error handling offer:', error);
        }
    }
    
    async handleAnswer(data) {
        try {
            const { sender, answer } = data;
            const peerConnection = this.peerConnections.get(sender);
            
            if (peerConnection && peerConnection.signalingState === 'have-local-offer') {
                await peerConnection.setRemoteDescription(new RTCSessionDescription(answer));
            }
            
        } catch (error) {
            console.error('Error handling answer:', error);
        }
    }
    
    async handleIceCandidate(data) {
        try {
            const { sender, ice_candidate } = data;
            const peerConnection = this.peerConnections.get(sender);
            
            if (peerConnection && ice_candidate) {
                await peerConnection.addIceCandidate(new RTCIceCandidate(ice_candidate));
            }
            
        } catch (error) {
            console.error('Error handling ICE candidate:', error);
        }
    }
    
    showError(message) {
        if (window.app) {
            window.app.showError(message);
        } else {
            alert(message);
        }
    }
    
    disconnect() {
        if (this.localStream) {
            this.localStream.getTracks().forEach(track => {
                track.stop();
            });
            this.localStream = null;
        }
        
        this.peerConnections.forEach((peerConnection) => {
            peerConnection.close();
        });
        this.peerConnections.clear();
        
        this.isAudioEnabled = false;
        this.updateMicrophoneButton();
        this.updateVoiceStatus('Disconnected');
    }
}