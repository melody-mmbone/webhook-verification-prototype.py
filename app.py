import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Attendees Database (3 required test attendees)
attendees_db = {
    "ATT001": {"name": "Alice Smith", "status": "UNCHECKED"},
    "ATT002": {"name": "Bsob Jones", "status": "UNCHECKED"},
    "ATT003": {"name": "Charlie Brown", "status": "UNCHECKED"}
}

class SolsticeKioskHandler(BaseHTTPRequestHandler):

    def send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    # POST Endpoints: QR Scan & Webhook Callback
    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}

        # 1. QR SCAN: Queues request & updates UI status to PENDING
        if path == "/scan":
            attendee_id = payload.get("attendee_id")
            attendee = attendees_db.get(attendee_id)

            if not attendee:
                return self.send_json(404, {"error": "Attendee not found"})

            # DUPLICATE GUARD: Prevent second badge request
            if attendee["status"] in ["PRINT_PENDING", "CHECKED_IN"]:
                return self.send_json(409, {
                    "error": "Duplicate scan rejected. Badge already requested or printed.",
                    "status": attendee["status"]
                })

            # Transition state & publish to mock queue
            attendee["status"] = "PRINT_PENDING"
            print(f"[MQ-PUBLISH] Print job dispatched for {attendee_id}")

            return self.send_json(202, {
                "message": "Badge print request queued",
                "ui_status": "PENDING",
                "attendee_id": attendee_id
            })

        # 2. WEBHOOK: Async callback from vendor printer
        elif path == "/webhook/print-completed":
            attendee_id = payload.get("attendee_id")
            print_status = payload.get("status")
            attendee = attendees_db.get(attendee_id)

            if attendee and print_status == "SUCCESS":
                attendee["status"] = "CHECKED_IN"
                print(f"[WEBHOOK] Confirmation received for {attendee_id}. UI: CHECKED_IN")
                return self.send_json(200, {"status": "updated", "ui_status": "CHECKED_IN"})

            return self.send_json(400, {"error": "Invalid payload"})

    # GET Endpoint: Query UI status
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/attendee":
            attendee_id = parse_qs(parsed.query).get("id", [None])[0]
            attendee = attendees_db.get(attendee_id)
            if attendee:
                return self.send_json(200, {"attendee_id": attendee_id, **attendee})
            return self.send_json(404, {"error": "Not found"})

if __name__ == "__main__":
    server = HTTPServer(("localhost", 8080), SolsticeKioskHandler)
    print("[SERVER] Solstice Kiosk Service running on http://localhost:8080")
    server.serve_forever()