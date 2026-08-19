import hmac
import hashlib
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Shared secret key for HMAC verification
WEBHOOK_SECRET = b"supersecretkey1283"

# Local stock cache
inventory_cache = {}

def verify_signature(payload: bytes, signature: str) -> bool:
    """Verifies HMAC SHA-256 signature against raw body bytes."""
    expected_sig = hmac.new(WEBHOOK_SECRET, payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_sig, signature)

class RefactoredStockHandler(BaseHTTPRequestHandler):
    
    # 1. PUSH ARCHITECTURE: Receive real-time webhook updates
    def do_POST(self):
        parsed_url = urlparse(self.path)
        
        if parsed_url.path == "/webhook":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length)
            signature = self.headers.get("X-Signature", "")

            # Verify signature using Assignment 1 recon prototype logic
            if not verify_signature(raw_body, signature):
                self.send_response(401)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"error": "Invalid signature"}')
                return

            try:
                payload = json.loads(raw_body.decode("utf-8"))
                sku = payload.get("sku")
                quantity = payload.get("quantity")

                if sku and quantity is not None:
                    inventory_cache[sku] = quantity
                    print(f"[WEBHOOK] Real-time cache updated: {sku} -> {quantity}")
                    
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(b'{"status": "success"}')
                else:
                    self.send_response(400)
                    self.end_headers()
            except json.JSONDecodeError:
                self.send_response(400)
                self.end_headers()

    # 2. QUERY ENDPOINT: Support queries read from cache
    def do_GET(self):
        parsed_url = urlparse(self.path)
        
        if parsed_url.path == "/stock":
            query_params = parse_qs(parsed_url.query)
            sku = query_params.get("sku", [None])[0]
            
            stock_level = inventory_cache.get(sku)
            
            if stock_level is not None:
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                res = json.dumps({"sku": sku, "in_stock": stock_level > 0, "quantity": stock_level})
                self.wfile.write(res.encode("utf-8"))
            else:
                self.send_response(404)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"error": "SKU not found in cache"}')

if __name__ == "__main__":
    # DEPRECATED: Polling thread removed in favor of push webhooks
    server = HTTPServer(("localhost", 8080), RefactoredStockHandler)
    print("[SERVER] Push Webhook & Query service running on http://localhost:8080")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[SERVER] Shutting down...")