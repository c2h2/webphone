#!/usr/bin/env python3
"""
HTTPS Test Script for WebPhone
Tests HTTPS connectivity and SSL certificate handling for WebPhone server.
"""

import requests
import ssl
import socket
import sys
import json
from urllib.parse import urlparse

def test_https_connection(url: str, verify_ssl: bool = False) -> dict:
    """Test HTTPS connection to WebPhone server"""
    results = {
        "url": url,
        "ssl_verify": verify_ssl,
        "tests": {}
    }
    
    # Disable SSL warnings for self-signed certificates
    if not verify_ssl:
        requests.packages.urllib3.disable_warnings()
    
    # Test 1: Basic HTTPS connection
    print(f"\n🔍 Testing HTTPS connection to {url}")
    try:
        response = requests.get(f"{url}/", verify=verify_ssl, timeout=5)
        results["tests"]["https_connection"] = {
            "status": "✅ PASS",
            "status_code": response.status_code,
            "details": "Successfully connected via HTTPS"
        }
        print(f"✅ HTTPS connection successful (Status: {response.status_code})")
    except requests.exceptions.SSLError as e:
        results["tests"]["https_connection"] = {
            "status": "❌ FAIL",
            "error": "SSL certificate verification failed",
            "details": str(e),
            "suggestion": "Try running with --no-ssl-verify for self-signed certificates"
        }
        print(f"❌ SSL certificate error: {e}")
    except requests.exceptions.ConnectionError as e:
        results["tests"]["https_connection"] = {
            "status": "❌ FAIL", 
            "error": "Connection failed",
            "details": str(e),
            "suggestion": "Ensure the server is running and accessible"
        }
        print(f"❌ Connection failed: {e}")
    except Exception as e:
        results["tests"]["https_connection"] = {
            "status": "❌ FAIL",
            "error": "Unexpected error",
            "details": str(e)
        }
        print(f"❌ Unexpected error: {e}")
    
    # Test 2: API endpoint
    print(f"\n🔍 Testing API endpoint {url}/api/users")
    try:
        response = requests.get(f"{url}/api/users", verify=verify_ssl, timeout=5)
        data = response.json()
        results["tests"]["api_endpoint"] = {
            "status": "✅ PASS",
            "status_code": response.status_code,
            "users_count": data.get("count", 0),
            "max_users": data.get("max_users", 0),
            "details": f"API working - {data.get('count', 0)}/{data.get('max_users', 0)} users"
        }
        print(f"✅ API endpoint working - {data.get('count', 0)}/{data.get('max_users', 0)} users")
    except Exception as e:
        results["tests"]["api_endpoint"] = {
            "status": "❌ FAIL",
            "error": "API request failed",
            "details": str(e)
        }
        print(f"❌ API endpoint failed: {e}")
    
    # Test 3: SSL certificate info
    print(f"\n🔍 Testing SSL certificate information")
    try:
        parsed_url = urlparse(url)
        hostname = parsed_url.hostname
        port = parsed_url.port or 443
        
        context = ssl.create_default_context()
        if not verify_ssl:
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
        with socket.create_connection((hostname, port), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                cipher = ssock.cipher()
                
                results["tests"]["ssl_certificate"] = {
                    "status": "✅ PASS",
                    "subject": cert.get("subject", []),
                    "issuer": cert.get("issuer", []),
                    "version": cert.get("version"),
                    "cipher": cipher,
                    "details": "SSL certificate information retrieved"
                }
                
                print(f"✅ SSL certificate info:")
                if cert.get("subject"):
                    for item in cert["subject"]:
                        print(f"   Subject: {item}")
                if cert.get("issuer"):
                    for item in cert["issuer"]:
                        print(f"   Issuer: {item}")
                if cipher:
                    print(f"   Cipher: {cipher[0]} {cipher[1]} {cipher[2]}")
                    
    except Exception as e:
        results["tests"]["ssl_certificate"] = {
            "status": "❌ FAIL",
            "error": "Failed to get certificate info",
            "details": str(e)
        }
        print(f"❌ SSL certificate info failed: {e}")
    
    # Test 4: HTTP to HTTPS redirect
    if url.startswith("https://"):
        http_url = url.replace("https://", "http://")
        print(f"\n🔍 Testing HTTP to HTTPS redirect from {http_url}")
        try:
            response = requests.get(http_url, allow_redirects=False, timeout=5)
            if response.status_code in [301, 302, 307, 308]:
                redirect_url = response.headers.get("Location", "")
                if redirect_url.startswith("https://"):
                    results["tests"]["https_redirect"] = {
                        "status": "✅ PASS",
                        "status_code": response.status_code,
                        "redirect_url": redirect_url,
                        "details": "HTTP properly redirects to HTTPS"
                    }
                    print(f"✅ HTTP redirects to HTTPS (Status: {response.status_code})")
                else:
                    results["tests"]["https_redirect"] = {
                        "status": "⚠️  WARN",
                        "status_code": response.status_code,
                        "redirect_url": redirect_url,
                        "details": "Redirect found but not to HTTPS"
                    }
                    print(f"⚠️  HTTP redirects but not to HTTPS: {redirect_url}")
            else:
                results["tests"]["https_redirect"] = {
                    "status": "⚠️  WARN",
                    "status_code": response.status_code,
                    "details": "No redirect configured"
                }
                print(f"⚠️  No HTTP to HTTPS redirect (Status: {response.status_code})")
        except Exception as e:
            results["tests"]["https_redirect"] = {
                "status": "❌ FAIL",
                "error": "Redirect test failed",
                "details": str(e)
            }
            print(f"❌ Redirect test failed: {e}")
    
    return results

def main():
    """Main test function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test HTTPS functionality for WebPhone")
    parser.add_argument("--url", default="https://localhost", help="Server URL to test")
    parser.add_argument("--ssl-verify", action="store_true", help="Verify SSL certificates")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    
    args = parser.parse_args()
    
    print("🚀 WebPhone HTTPS Test Suite")
    print("=" * 50)
    print(f"Target URL: {args.url}")
    print(f"SSL Verification: {'Enabled' if args.ssl_verify else 'Disabled (allows self-signed)'}")
    
    results = test_https_connection(args.url, args.ssl_verify)
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 50)
    
    total_tests = len(results["tests"])
    passed_tests = sum(1 for test in results["tests"].values() if test["status"].startswith("✅"))
    failed_tests = sum(1 for test in results["tests"].values() if test["status"].startswith("❌"))
    warning_tests = sum(1 for test in results["tests"].values() if test["status"].startswith("⚠️"))
    
    print(f"Total tests: {total_tests}")
    print(f"✅ Passed: {passed_tests}")
    print(f"❌ Failed: {failed_tests}")
    print(f"⚠️  Warnings: {warning_tests}")
    
    if args.json:
        print(f"\n📄 JSON Results:")
        print(json.dumps(results, indent=2))
    
    # Recommendations
    if failed_tests > 0:
        print(f"\n💡 Troubleshooting Tips:")
        print("- Ensure the WebPhone server is running")
        print("- Check that Caddy is configured and running")
        print("- For self-signed certificates, use --no-ssl-verify")
        print("- Verify firewall settings allow HTTPS (port 443)")
        return 1
    elif warning_tests > 0:
        print(f"\n💡 Recommendations:")
        print("- Consider enabling HTTP to HTTPS redirect")
        print("- Review SSL certificate configuration")
        return 0
    else:
        print(f"\n🎉 All tests passed! Your HTTPS setup is working correctly.")
        return 0

if __name__ == "__main__":
    sys.exit(main())