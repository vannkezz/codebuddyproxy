"""
CodeBuddy Proxy for Vercel - OpenAI-compatible API
Deploy this folder to Vercel, set CODEBUDDY_API_KEY env var.
"""

from http.server import BaseHTTPRequestHandler
import json
import os
import urllib.request
import urllib.error

CODEBUDDY_API_KEY = os.environ.get("CODEBUDDY_API_KEY", "")
CODEBUDDY_UPSTREAM = "https://api.codebuddy.ai/v1"


class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            
            # Forward to CodeBuddy API
            req = urllib.request.Request(
                f"{CODEBUDDY_UPSTREAM}{self.path}",
                data=body,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {CODEBUDDY_API_KEY}",
                },
                method="POST",
            )
            
            with urllib.request.urlopen(req, timeout=120) as resp:
                response_body = resp.read()
                self.send_response(resp.status)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(response_body)
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="ignore")
            self.send_response(e.code)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": error_body}).encode())
            
        except Exception as e:
            self.send_response(500)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())

    def do_GET(self):
        # Health check / models endpoint
        if self.path == "/v1/models" or self.path == "/":
            self.send_response(200)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "object": "list",
                "data": [
                    {"id": "gemini-2.5-pro", "object": "model"},
                    {"id": "gemini-2.5-flash", "object": "model"},
                    {"id": "claude-sonnet-4", "object": "model"},
                ]
            }).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
