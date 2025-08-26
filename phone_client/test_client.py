#!/usr/bin/env python3
"""
WebPhone Client Test Script
Tests basic functionality of the WebPhone client without connecting to server.
"""

import sys
import logging

def test_imports():
    """Test if all required packages can be imported"""
    print("Testing imports...")
    
    try:
        import socketio
        print("✓ socketio imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import socketio: {e}")
        return False
    
    try:
        import sounddevice as sd
        print("✓ sounddevice imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import sounddevice: {e}")
        return False
    
    try:
        import numpy as np
        print("✓ numpy imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import numpy: {e}")
        return False
    
    try:
        from aiortc import RTCPeerConnection
        print("✓ aiortc imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import aiortc: {e}")
        return False
    
    try:
        import requests
        print("✓ requests imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import requests: {e}")
        return False
    
    return True

def test_audio_devices():
    """Test audio device availability"""
    print("\nTesting audio devices...")
    
    try:
        import sounddevice as sd
        
        devices = sd.query_devices()
        print(f"Found {len(devices)} audio devices:")
        
        input_devices = []
        output_devices = []
        
        for i, device in enumerate(devices):
            device_type = []
            if device['max_input_channels'] > 0:
                device_type.append("input")
                input_devices.append(i)
            if device['max_output_channels'] > 0:
                device_type.append("output")
                output_devices.append(i)
            
            print(f"  {i}: {device['name']} ({', '.join(device_type)})")
        
        print(f"✓ Found {len(input_devices)} input devices")
        print(f"✓ Found {len(output_devices)} output devices")
        
        if len(input_devices) == 0:
            print("⚠ Warning: No input devices found")
        if len(output_devices) == 0:
            print("⚠ Warning: No output devices found")
        
        # Test default devices
        try:
            default_input = sd.query_devices(kind='input')
            print(f"✓ Default input device: {default_input['name']}")
        except Exception as e:
            print(f"✗ No default input device: {e}")
        
        try:
            default_output = sd.query_devices(kind='output')
            print(f"✓ Default output device: {default_output['name']}")
        except Exception as e:
            print(f"✗ No default output device: {e}")
        
        return True
    except Exception as e:
        print(f"✗ Audio device test failed: {e}")
        return False

def test_client_creation():
    """Test creating a WebPhone client instance"""
    print("\nTesting client creation...")
    
    try:
        from client import WebPhoneClient, ClientConfig
        
        config = ClientConfig(
            server_url="http://localhost:5000",
            username="TestClient",
            auto_reconnect=False  # Don't auto-reconnect during test
        )
        
        client = WebPhoneClient(config)
        print("✓ WebPhone client created successfully")
        
        # Test configuration
        assert client.config.server_url == "http://localhost:5000"
        assert client.config.username == "TestClient"
        assert client.config.auto_reconnect == False
        print("✓ Client configuration is correct")
        
        return True
    except Exception as e:
        print(f"✗ Client creation test failed: {e}")
        return False

def test_audio_handler():
    """Test AudioHandler creation"""
    print("\nTesting audio handler...")
    
    try:
        from client import AudioHandler, ClientConfig
        
        config = ClientConfig()
        audio_handler = AudioHandler(config)
        print("✓ AudioHandler created successfully")
        
        # Test audio handler properties
        assert audio_handler.config is not None
        assert audio_handler.input_stream is None
        assert audio_handler.output_stream is None
        assert not audio_handler.is_recording
        print("✓ AudioHandler properties are correct")
        
        return True
    except Exception as e:
        print(f"✗ AudioHandler test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("WebPhone Client Test Suite")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_audio_devices,
        test_client_creation,
        test_audio_handler
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"✗ Test {test.__name__} crashed: {e}")
            failed += 1
        print()
    
    print("=" * 40)
    print(f"Test Summary: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("✓ All tests passed! WebPhone client is ready to use.")
        return 0
    else:
        print("✗ Some tests failed. Please check the error messages above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())