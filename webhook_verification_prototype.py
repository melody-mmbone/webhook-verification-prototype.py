import hmac
import hashlib
import json
import time

# Shared secret key between webhook sender and receiver
WEBHOOK_SECRET = "northstar_secret_key_2026"

def generate_signature(payload_bytes: bytes, secret: str) -> str:
    """Generates an HMAC SHA-256 signature for the raw payload bytes."""
    return hmac.new(secret.encode('utf-8'), payload_bytes, hashlib.sha256).hexdigest()

def verify_webhook(payload_bytes: bytes, received_signature: str, secret: str) -> bool:
    """Verifies the received signature matches the computed signature safely."""
    expected_signature = generate_signature(payload_bytes, secret)
    # compare_digest prevents timing attacks
    return hmac.compare_digest(expected_signature, received_signature)

# 1. Simulate Webhook Payload Data
payload = {
    "event": "inventory.updated",
    "sku": "SKU-PROD-99",
    "quantity": 120,
    "timestamp": int(time.time())
}
raw_bytes = json.dumps(payload).encode('utf-8')

# 2. Simulate Valid & Invalid Signatures
valid_sig = generate_signature(raw_bytes, WEBHOOK_SECRET)
tampered_sig = "a1b2c3d4e5f67890badsignature123456789"

# 3. Test Verification
print("=== Webhook Verification Recon Prototype ===")
print(f"Payload: {payload}")
print(f"Generated HMAC SHA-256 Signature: {valid_sig}\n")

# Test 1: Valid Webhook Request
if verify_webhook(raw_bytes, valid_sig, WEBHOOK_SECRET):
    print(" [PASS] Valid Webhook: Signature verified (Status 200 OK)")
else:
    print(" [FAIL] Valid Webhook rejected")

# Test 2: Tampered / Unauthorized Request
if not verify_webhook(raw_bytes, tampered_sig, WEBHOOK_SECRET):
    print(" [PASS] Tampered Webhook: Rejected bad signature (Status 401 Unauthorized)")
else:
    print(" [FAIL] Tampered signature was accepted")
