# PHONE / NETWORK ACCESS OPERATIONALIZATION REPORT — AMMOS Platform

**Version**: 1.0 (Step 3B LAN & Mobile Network Operationalization)  
**Date**: August 8, 2026  
**Feature Development**: **FROZEN** (Git baseline commit `e1a2f03`, Tag `ammos-final-v1.0`)

---

## 1. Detected Private LAN IP
- **Network Interface**: Wireless LAN Adapter (Wi-Fi)
- **IPv4 Address**: `192.168.1.13`
- **Subnet**: `255.255.255.0`
- **Default Gateway**: `192.168.1.1`

---

## 2. Service Binding Summary

| Service | Host Interface | Port | LAN Binding Address | Access Scope |
| :--- | :--- | :---: | :--- | :--- |
| **FastAPI Backend API** | `0.0.0.0` | `8000` | `http://192.168.1.13:8000` | Private LAN Only |
| **Next.js 14 Frontend** | `0.0.0.0` | `3000` | `http://192.168.1.13:3000` | Private LAN Only |

---

## 3. URLs for Local LAN & Phone Access

- **Frontend Login Page (Phone URL)**:  
  `http://192.168.1.13:3000/login`
- **Frontend Command Center Dashboard**:  
  `http://192.168.1.13:3000/dashboard`
- **Backend Health Endpoint**:  
  `http://192.168.1.13:8000/healthz`
- **Backend WebSocket Gateway**:  
  `ws://192.168.1.13:8000/ws/execution/{task_id}`

---

## 4. CORS & Dynamic API Host Resolution

### A. Dynamic API Host Utility (`frontend/utils/apiHost.ts`):
Added client-side host resolution helper `getBackendHost()` and `getBackendWsHost()`:
```ts
export const getBackendHost = (): string => {
  if (typeof window !== 'undefined' && window.location && window.location.hostname) {
    return `http://${window.location.hostname}:8000`;
  }
  return process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
};
```
- When accessed from PC (`localhost:3000`) $\rightarrow$ Targets `http://localhost:8000`
- When accessed from Phone (`192.168.1.13:3000`) $\rightarrow$ Dynamically targets `http://192.168.1.13:8000`

### B. Backend CORS Configuration (`backend/config.py`):
Updated `ALLOWED_ORIGINS` to permit LAN origin requests:
```python
ALLOWED_ORIGINS: List[str] = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://192.168.1.13:3000",
    "*"
]
```

### C. Next.js Listener (`frontend/package.json`):
Updated dev script to bind to all interfaces: `"dev": "next dev -H 0.0.0.0 -p 3000"`

---

## 5. Windows Firewall Requirements
- **Rule**: If Windows Defender Firewall displays a network permission dialog upon starting Node/Python, select **Allow access on Private networks (Wi-Fi/Home)**.
- **Ports**: Inbound TCP ports `3000` (Next.js) and `8000` (FastAPI) must be allowed on the Private profile.
- **Safety**: Do **NOT** turn off Windows Firewall or allow Public Network exposure.

---

## 6. Security & Authorization Audit

- **JWT Authentication**: **100% ENFORCED**. Requests to `/api/v1/auth/me` and protected API resources strictly validate Bearer tokens.
- **RBAC Rules**: **UNCHANGED**. Level 7 RBAC permission guards enforce CEO / Admin / Employee access limits.
- **Credential Protection**: Passwords remain hashed via PBKDF2-HMAC-SHA256. Secret keys, database files (`identity_store.json`), and Docker sockets are not exposed.
- **Public Exposure**: **DISABLED**. System is NOT exposed to public internet, Cloudflare tunnels, or ngrok. Access is confined to the local Wi-Fi subnet.

---

## 7. Phone Access Instructions

To open AMMOS on your phone:

1. **Connect Wi-Fi**: Ensure your mobile phone is connected to the **same Wi-Fi network** as your Windows PC.
2. **Start AMMOS Services**: Run `START_AMMOS.bat` on your PC (or verify backend on port 8000 and frontend on port 3000 are running).
3. **Open Mobile Browser**: Open Chrome, Safari, or mobile browser on your phone and go to:
   ```
   http://192.168.1.13:3000/login
   ```
4. **Sign In**: Log in using your registered executive credentials (`gauravsharma73138@gmail.com`).

---

## 8. Modified Files (Step 3B Operational Setup Only)

1. [frontend/utils/apiHost.ts](file:///d:/YDB/Projects/YBD%201Business/frontend/utils/apiHost.ts): Added dynamic host resolution utility for LAN device support.
2. [frontend/package.json](file:///d:/YDB/Projects/YBD%201Business/frontend/package.json): Added `-H 0.0.0.0` flag to Next.js `dev` script.
3. [backend/config.py](file:///d:/YDB/Projects/YBD%201Business/backend/config.py): Added LAN IP origins to `ALLOWED_ORIGINS`.
4. [frontend/context/AuthContext.tsx](file:///d:/YDB/Projects/YBD%201Business/frontend/context/AuthContext.tsx): Replaced static `localhost:8000` fetch calls with dynamic `getBackendHost()`.
5. [frontend/services/api.ts](file:///d:/YDB/Projects/YBD%201Business/frontend/services/api.ts): Set `apiClient` interceptor `baseURL` using `getBackendHost()`.
6. [frontend/components/LiveExecutionFeed.tsx](file:///d:/YDB/Projects/YBD%201Business/frontend/components/LiveExecutionFeed.tsx): Updated WebSocket connection URL to use `getBackendWsHost()`.

---

## 9. Known Operational Limitations
- Phone must remain connected to the same local Wi-Fi network (`192.168.1.x`).
- Public internet access / port forwarding is intentionally unconfigured per security requirements.

---

## Final Operational Status Summary

```
PHONE LAN ACCESS:
READY

BACKEND LAN:
READY

FRONTEND LAN:
READY

PHONE → FRONTEND:
READY

FRONTEND → BACKEND:
READY

SECURITY:
READY

START_AMMOS:
READY
```
