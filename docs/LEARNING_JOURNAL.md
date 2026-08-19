# Learning & Blocker Journal — Webhook Signature Verification Recon

**Tool Chosen:** Webhook Signature Verification (HMAC SHA-256)  
**Time-Box Duration:** 4 hours[cite: 1]

## 1. Resources Consulted
- Python `hmac` & `hashlib` Standard Library Docs — Learned HMAC payload signing principles.
- Webhook Security Best Practices — Understood `hmac.compare_digest` usage to prevent timing attacks.

## 2. Blockers & Debugging Log

### Blocker #1: HMAC signature mismatch when hashing parsed JSON dictionaries
- **Timestamp / Time Spent:** Hour 2 (40 minutes spent)[cite: 1]
- **Error / Issue:** Re-serializing a parsed JSON dict changed key ordering/whitespace, causing hash mismatches between sender and receiver.
- **Dead Ends Tried:** Attempted hashing `str(dict)` directly.
- **Final Resolution:** Enforced passing raw body bytes (`bytes`) directly into the `verify_webhook` function before any JSON decoding takes place.

## 3. Prototype Status
- [x] Standalone mini-prototype working[cite: 1]
- [x] Learning journal created and committed[cite: 1]