#!/bin/bash

# WebPhone Startup Script
echo "🚀 Starting WebPhone Application..."

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 to continue."
    exit 1
fi

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3 to continue."
    exit 1
fi

# Install requirements if needed
echo "📦 Checking Python dependencies..."
pip3 install -r requirements.txt

# Initialize database if it doesn't exist
if [ ! -f "chat.db" ]; then
    echo "🗃️ Initializing database..."
    python3 database.py init
else
    echo "✅ Database already exists"
fi

# Test database connection
echo "🔍 Testing database connection..."
python3 database.py test

# Start the Flask application
echo ""
echo "🌐 Starting WebPhone server..."
echo "📱 Access the application at: http://localhost:5000"
echo "🛑 Press Ctrl+C to stop the server"
echo ""

python3 app.py