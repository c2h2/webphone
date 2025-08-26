class ChatHandler {
    constructor(socket, username) {
        this.socket = socket;
        this.username = username;
        this.users = new Set();
        
        this.setupSocketEvents();
        this.loadRecentMessages();
    }
    
    setupSocketEvents() {
        this.socket.on('message', (data) => {
            this.displayMessage(data);
        });
        
        this.socket.on('user_joined', (data) => {
            this.updateUsersList(data);
            this.displaySystemMessage(`${data.username} joined the chat`);
        });
        
        this.socket.on('user_left', (data) => {
            this.updateUsersList(data);
            this.displaySystemMessage(`${data.username} left the chat`);
        });
        
        this.socket.on('users_list', (data) => {
            this.updateUsersList(data);
        });
        
        this.socket.emit('get_users');
    }
    
    async loadRecentMessages() {
        try {
            const response = await fetch('/api/messages');
            const messages = await response.json();
            
            if (messages.length > 0) {
                const welcomeMessage = document.querySelector('.welcome-message');
                if (welcomeMessage) {
                    welcomeMessage.remove();
                }
                
                messages.reverse().forEach(message => {
                    this.displayMessage(message, false);
                });
                
                this.scrollToBottom();
            }
        } catch (error) {
            console.error('Error loading recent messages:', error);
        }
    }
    
    sendMessage(message) {
        if (!message.trim()) return;
        
        this.socket.emit('message', {
            username: this.username,
            message: message.trim()
        });
    }
    
    displayMessage(data, shouldScroll = true) {
        const welcomeMessage = document.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.remove();
        }
        
        const messagesContainer = document.getElementById('messagesContainer');
        const messageElement = this.createMessageElement(data);
        
        messagesContainer.appendChild(messageElement);
        
        if (shouldScroll) {
            this.scrollToBottom();
        }
        
        this.limitMessages();
    }
    
    displaySystemMessage(message) {
        const messagesContainer = document.getElementById('messagesContainer');
        
        const systemMessage = document.createElement('div');
        systemMessage.className = 'message system';
        systemMessage.innerHTML = `
            <div class="message-content">${this.escapeHtml(message)}</div>
        `;
        
        messagesContainer.appendChild(systemMessage);
        this.scrollToBottom();
        this.limitMessages();
    }
    
    createMessageElement(data) {
        const messageElement = document.createElement('div');
        messageElement.className = `message ${data.username === this.username ? 'self' : ''}`;
        
        const timestamp = this.formatTimestamp(data.timestamp);
        const avatar = this.generateAvatar(data.username);
        
        messageElement.innerHTML = `
            <div class="message-header">
                <div class="message-sender-info">
                    ${data.username !== this.username ? `<span class="user-avatar">${avatar}</span>` : ''}
                    <span class="message-sender">${this.escapeHtml(data.username)}</span>
                </div>
                <span class="message-time">${timestamp}</span>
            </div>
            <div class="message-content">${this.escapeHtml(data.message)}</div>
        `;
        
        return messageElement;
    }
    
    updateUsersList(data) {
        const usersList = document.getElementById('usersList');
        const usersCount = document.getElementById('usersCount');
        
        this.users = new Set(data.users || []);
        
        usersCount.textContent = `${data.count || this.users.size}/10`;
        
        if (this.users.size === 0) {
            usersList.innerHTML = '<div class="no-users">No users online</div>';
            return;
        }
        
        usersList.innerHTML = '';
        
        const sortedUsers = Array.from(this.users).sort((a, b) => {
            if (a === this.username) return -1;
            if (b === this.username) return 1;
            return a.localeCompare(b);
        });
        
        sortedUsers.forEach(username => {
            const userElement = this.createUserElement(username);
            usersList.appendChild(userElement);
        });
    }
    
    createUserElement(username) {
        const userElement = document.createElement('div');
        userElement.className = `user-item ${username === this.username ? 'self' : ''}`;
        
        const avatar = this.generateAvatar(username);
        const displayName = username === this.username ? `${username} (You)` : username;
        
        userElement.innerHTML = `
            <span class="user-avatar">${avatar}</span>
            <span class="user-name">${this.escapeHtml(displayName)}</span>
            <span class="user-status">
                <i class="fas fa-circle"></i>
            </span>
        `;
        
        return userElement;
    }
    
    generateAvatar(username) {
        return username.charAt(0).toUpperCase();
    }
    
    formatTimestamp(timestamp) {
        const date = new Date(timestamp);
        const now = new Date();
        
        if (date.toDateString() === now.toDateString()) {
            return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        } else {
            const yesterday = new Date(now);
            yesterday.setDate(yesterday.getDate() - 1);
            
            if (date.toDateString() === yesterday.toDateString()) {
                return `Yesterday ${date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
            } else {
                return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
            }
        }
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    scrollToBottom() {
        const messagesContainer = document.getElementById('messagesContainer');
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    limitMessages() {
        const messagesContainer = document.getElementById('messagesContainer');
        const messages = messagesContainer.querySelectorAll('.message:not(.system)');
        const maxMessages = 100;
        
        if (messages.length > maxMessages) {
            const messagesToRemove = messages.length - maxMessages;
            for (let i = 0; i < messagesToRemove; i++) {
                messages[i].remove();
            }
        }
    }
    
    showTypingIndicator(username) {
        const messagesContainer = document.getElementById('messagesContainer');
        const existingIndicator = messagesContainer.querySelector('.typing-indicator');
        
        if (existingIndicator) {
            return;
        }
        
        const typingIndicator = document.createElement('div');
        typingIndicator.className = 'message typing-indicator';
        typingIndicator.innerHTML = `
            <div class="message-header">
                <span class="message-sender">${this.escapeHtml(username)}</span>
            </div>
            <div class="message-content">
                <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;
        
        messagesContainer.appendChild(typingIndicator);
        this.scrollToBottom();
        
        setTimeout(() => {
            if (typingIndicator.parentNode) {
                typingIndicator.remove();
            }
        }, 3000);
    }
    
    hideTypingIndicator() {
        const messagesContainer = document.getElementById('messagesContainer');
        const typingIndicator = messagesContainer.querySelector('.typing-indicator');
        
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    
    searchMessages(query) {
        const messagesContainer = document.getElementById('messagesContainer');
        const messages = messagesContainer.querySelectorAll('.message:not(.system)');
        
        if (!query.trim()) {
            messages.forEach(message => {
                message.style.display = '';
                message.classList.remove('highlight');
            });
            return;
        }
        
        const searchTerm = query.toLowerCase();
        let foundCount = 0;
        
        messages.forEach(message => {
            const content = message.querySelector('.message-content').textContent.toLowerCase();
            const sender = message.querySelector('.message-sender').textContent.toLowerCase();
            
            if (content.includes(searchTerm) || sender.includes(searchTerm)) {
                message.style.display = '';
                message.classList.add('highlight');
                foundCount++;
            } else {
                message.style.display = 'none';
                message.classList.remove('highlight');
            }
        });
        
        return foundCount;
    }
    
    exportChat() {
        const messagesContainer = document.getElementById('messagesContainer');
        const messages = messagesContainer.querySelectorAll('.message:not(.system)');
        
        let chatContent = `WebPhone Chat Export\n`;
        chatContent += `Exported on: ${new Date().toLocaleString()}\n`;
        chatContent += `Participants: ${Array.from(this.users).join(', ')}\n`;
        chatContent += `Total messages: ${messages.length}\n\n`;
        chatContent += `${'='.repeat(50)}\n\n`;
        
        messages.forEach(message => {
            const sender = message.querySelector('.message-sender').textContent;
            const content = message.querySelector('.message-content').textContent;
            const time = message.querySelector('.message-time').textContent;
            
            chatContent += `[${time}] ${sender}: ${content}\n`;
        });
        
        const blob = new Blob([chatContent], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `webphone-chat-${new Date().toISOString().split('T')[0]}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }
    
    getStats() {
        const messagesContainer = document.getElementById('messagesContainer');
        const messages = messagesContainer.querySelectorAll('.message:not(.system)');
        
        const stats = {
            totalMessages: messages.length,
            userMessageCount: {},
            totalUsers: this.users.size,
            onlineUsers: Array.from(this.users)
        };
        
        messages.forEach(message => {
            const sender = message.querySelector('.message-sender').textContent.replace(' (You)', '');
            stats.userMessageCount[sender] = (stats.userMessageCount[sender] || 0) + 1;
        });
        
        return stats;
    }
}