# Webhook Verification & Inventory Service

## Overview
This service manages real-time stock availability for Northstar Retail Co. Originally designed around a 5-minute polling loop, the application was pivoted to an event-driven push architecture using HMAC-verified webhooks.



## Architecture Shift

* **Old Architecture (Deprecated):** Scheduled background worker thread polling the upstream warehouse API every 5 minutes.
* **New Architecture (Push Webhooks):** Real-time HTTP POST endpoint receiving inventory updates secured with HMAC SHA-256 signatures.



## API Specifications

### 1. Receive Webhook Update
* **Endpoint:** `POST /webhook`
* **Header:** `X-Signature: <HMAC_SHA256_HEX_DIGEST>`
* **Payload:**
  ```json
  {
    "sku": "SKU-PROD-99",
    "quantity": 120
  }Status Codes:

200 OK — Signature valid & cache updated

401 Unauthorized — Invalid or missing HMAC signature

2. Query Stock Level
Endpoint: GET /stock?sku=SKU-PROD-99

Payload:

JSON
{
  "sku": "SKU-PROD-99",
  "in_stock": true,
  "quantity": 120
}
Status Codes:

200 OK — SKU found

404 Not Found — SKU not in local cache

Security Model
Incoming webhooks are verified against a shared secret using HMAC SHA-256. Verification takes raw payload bytes prior to JSON parsing to avoid serialization mismatches, and compares signatures using hmac.compare_digest to prevent timing attacks.
