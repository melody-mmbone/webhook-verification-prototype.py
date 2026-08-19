
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Local stock cache
inventory_cache = {}
cache_lock = threading.Lock()

# 1. Background Warehouse API Poller (Runs every 5 minutes)
def poll_warehouse_api():
    while True:
        print("[POLLER] Polling upstream warehouse API...")
        # Simulated data fetched from upstream warehouse API
        warehouse_data = {
            "SKU-PROD-99": 120,
            "SKU-PROD-100": 15,
            "SKU-PROD-101": 0
        }
        
        with cache_lock:
            inventory_cache.update(warehouse_data)
            print(f"[CACHE] Cached stock updated: {inventory_cache}")
        
        # Poll every 5 minutes (300 seconds)
        time.sleep(300) 

# Start polling thread in background
poller_thread = threading.Thread(target=poll_warehouse_api, daemon=True)
poller_thread.start()

# 2. Query Endpoint HTTP Handler
class StockQueryHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        
        if parsed_url.path == "/stock":
            query_params = parse_qs(parsed_url.query)
            sku = query_params.get("sku", [None])[0]
            
            with cache_lock:
                stock_level = inventory_cache.get(sku)
            
            if stock_level is not None:
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                response = f'{{"sku": "{sku}", "in_stock": {str(stock_level > 0).lower()}, "quantity": {stock_level}}}'
                self.wfile.write(response.encode("utf-8"))
            else:
                self.send_response(404)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"error": "SKU not found in cache"}')
        else:
            self.send_response(400)
            self.end_headers()

if __name__ == "__main__":
    server = HTTPServer(("localhost", 8080), StockQueryHandler)
    print("[SERVER] Query endpoint running on http://localhost:8080/stock?sku=SKU-PROD-99")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[SERVER] Shutting down...")