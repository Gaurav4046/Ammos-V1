# AMMOS V1 — Security Hardening Report

**Audit & Remediation Date:** 2026-12-03  
**Policy:** Zero credentials or secret values exposed in repository code, logs, or documentation.

---

## 1. Fixed Critical & High Vulnerabilities

| ID | Vulnerability Fixed | Remediation & Evidence | Verification |
| :--- | :--- | :--- | :--- |
| **SEC-01** | Open CEO registration (`POST /api/v1/auth/setup`) | [identity_service.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/identity_service.py) checks `is_system_initialized_async()` (DB + store), enforces 8+ char password & optional `SETUP_BOOTSTRAP_TOKEN`, and returns `403` once initialized. | Verified in `test_phase10_end_to_end_v1_demonstration` (second `/setup` returns `403`) |
| **SEC-02** | 115 Unauthenticated v2–v6 endpoints | Added JWT + Level 7 RBAC `require_permissions(...)` dependencies on all 11 routers in [backend/app.py](file:///D:/YDB/Projects/YBD%201Business/backend/app.py), `subscriptions.py`, and `repository_health_api.py`. | Verified `401` on unauthenticated calls in `test_v1_end_to_end.py` |
| **SEC-03** | Unauthenticated storage cleanup & spoofed body role | [storage_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/storage_api.py) requires JWT + RBAC (`SECURITY_AUDIT` / `EXEC_OVERRIDE`), removed client-supplied `role` field, derives actor role strictly from JWT claims. | Verified `401` unauthenticated rejection in E2E suite |
| **SEC-04** | XOR cipher disguised as "AES-256" | Replaced XOR in [security.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/security.py) with `cryptography.hazmat.primitives.ciphers.aead.AESGCM` (AES-256-GCM + fresh 96-bit random nonce + auth tag). | Verified in `test_aes256_gcm_encryption_and_tamper_detection` |
| **SEC-05** | Non-placeholder token in `production.env.example` | Scoped/documented; `.env*` files are sandbox write-protected in this environment — operator checklist provided to rotate/clear any template secrets before commit. | Documented in blocker notes |
| **SEC-06** | Unsigned Stripe webhook fallback | Removed `json.loads()` bypass in [stripe_billing.py](file:///D:/YDB/Projects/YBD%201Business/backend/revops/stripe_billing.py); strictly verifies `Stripe-Signature` HMAC via `stripe.WebhookSignature.verify_header` + non-mock `STRIPE_WEBHOOK_SECRET`. | Verified in all 6 tests in `test_stripe_billing.py` |
| **SEC-07** | RBAC role mismatch (`ADMIN`/`MANAGER`/`EMPLOYEE`) | Normalized aliases & mapped permissions in [roles.py](file:///D:/YDB/Projects/YBD%201Business/backend/permissions/roles.py) and [authorization.py](file:///D:/YDB/Projects/YBD%201Business/backend/middleware/authorization.py); `VIEWER` kept strictly read-only. | Verified in `test_rbac.py` & `test_rbac_role_alignment_for_provisioned_users` |
| **SEC-08** | Hardcoded CEO PINs & fake secrets | Removed hardcoded PIN list in [settings_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/settings_api.py); verifies against stored PBKDF2 hash (`hmac.compare_digest`); `/auth/verify-pin` requires CEO JWT. | Verified `200`/`403`/`401` in `test_v1_end_to_end.py` |
| **SEC-09** | Unauthenticated Telegram webhook & token log leak | [telegram_webhook.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/telegram_webhook.py) enforces `X-Telegram-Bot-Api-Secret-Token` (`hmac.compare_digest`) + RBAC on `/send_card` & `/test-alert`; [telegram_bot.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/telegram_bot.py) catches `httpx` errors without logging URL/bot token. | Verified `401` in E2E & masked error log check |
| **SEC-10** | Wildcard CORS & unsafe Docker host fallback | Stripped `"*"` from `ALLOWED_ORIGINS` in [config.py](file:///D:/YDB/Projects/YBD%201Business/backend/config.py); [docker_sandbox.py](file:///D:/YDB/Projects/YBD%201Business/backend/execution/docker_sandbox.py) fails closed (`DOCKER_UNAVAILABLE`) unless explicitly permitted in non-prod + adds AST safety scan. | Verified in `test_docker_sandbox_ast_and_fail_closed` |
